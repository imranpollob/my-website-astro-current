import random
import statistics

import pytest

from solution import (MedianFinder, MedianFinderCounts, MedianFinderInsort, MedianFinderSizesOnly,
                      MedianFinderSort, counts_walk, heap_trace, run, sizes_only_trace, sort_steps)

RUNGS = [MedianFinderSort, MedianFinderInsort, MedianFinder]
ALL = RUNGS + [MedianFinderCounts]


def brute(ops):
    """Independent check: the statistics module's median of everything added so far."""
    seen, out = [], []
    for op in ops:
        if op[0] == "add":
            seen.append(op[1])
        else:
            out.append(statistics.median(seen))
    return out


def close(a, b):
    return len(a) == len(b) and all(abs(x - y) <= 1e-5 for x, y in zip(a, b))


# ---------- the official example ----------
OFFICIAL = [("add", 1), ("add", 2), ("find",), ("add", 3), ("find",)]


def test_official():
    for cls in ALL:
        assert close(run(cls, OFFICIAL), [1.5, 2.0]), cls.__name__


# ---------- our example (cover, problem cards, walks) ----------
WALK1 = [("add", 8), ("add", -3), ("find",), ("add", 11), ("find",)]
WALK2 = [("add", 8), ("add", 1), ("add", -6), ("find",)]
OPS = WALK1 + WALK2


def test_our_example():
    want = [2.5, 8, 4.5]
    assert brute(OPS) == want
    for cls in RUNGS:
        assert run(cls, OPS) == want, cls.__name__


def test_problem_cards():
    # eight and minus three sort to minus three and eight; the average is two and a half
    assert sorted([8, -3]) == [-3, 8] and (-3 + 8) / 2 == 2.5
    # eleven arrives: three numbers, the middle is eight
    assert sorted([8, -3, 11]) == [-3, 8, 11]


def test_walk1_trace():
    t = heap_trace(WALK1)
    assert t[0] == ("add", 8, "L", None, [8], [])
    assert t[1] == ("add", -3, "L", ("L>R", 8), [-3], [8])
    assert t[2] == ("find", 2.5, [-3], [8])
    assert t[3] == ("add", 11, "R", ("R>L", 8), [-3, 8], [11])
    assert t[4] == ("find", 8, [-3, 8], [11])


def test_walk2_trace():
    t = heap_trace(OPS)[5:]
    # the second eight equals the left top, so it goes left; the left has two extra, an eight moves right
    assert t[0] == ("add", 8, "L", ("L>R", 8), [-3, 8], [8, 11])
    assert t[1] == ("add", 1, "L", None, [-3, 1, 8], [8, 11])
    assert t[2] == ("add", -6, "L", ("L>R", 8), [-6, -3, 1], [8, 8, 11])
    assert t[3] == ("find", 4.5, [-6, -3, 1], [8, 8, 11])


def test_left_keeps_the_extra():
    rnd = random.Random(7)
    m = MedianFinder()
    for _ in range(2000):
        m.addNum(rnd.randint(-50, 50))
        assert len(m.lo) == len(m.hi) or len(m.lo) == len(m.hi) + 1
        assert not m.hi or -m.lo[0] <= m.hi[0]


def test_think_first_card():
    # five numbers, middle twenty; four arrives, median between fifteen and twenty; forty arrives, back to twenty
    row = [12, 15, 20, 26, 31]
    assert statistics.median(row) == 20
    assert statistics.median(row + [4]) == 17.5
    assert statistics.median(row + [4, 40]) == 20


def test_insort_card():
    # the sorted list -3, 8, 11 takes a one: eight and eleven shift right
    m = MedianFinderInsort()
    for v in (8, -3, 11):
        m.addNum(v)
    m.addNum(1)
    assert m.nums == [-3, 1, 8, 11]


def test_watch_out_card():
    sides, lo, hi = sizes_only_trace([7, 1, 4])
    assert sides == ["L", "R", "L"] and lo == [4, 7] and hi == [1]
    assert run(MedianFinderSizesOnly, [("add", 7), ("add", 1), ("add", 4), ("find",)]) == [7]
    assert run(MedianFinder, [("add", 7), ("add", 1), ("add", 4), ("find",)]) == [4]


def test_counts_card():
    nums = [40, 97, 3, 40, 62]
    k, steps, v = counts_walk(nums)
    assert k == 3 and v == 40
    assert steps == [(3, 1, 1), (40, 2, 3)]
    assert run(MedianFinderCounts, [("add", x) for x in nums] + [("find",)]) == [40]


def test_cost_numbers():
    # alternate add and find for fifty thousand calls: the sorts add up to billions of steps
    assert 4e9 < sort_steps(50_000) < 5e9
    # sorted insert, 25,000 adds, worst case every number is the smallest: n(n-1)/2 shifts
    assert 25_000 * 24_999 // 2 == 312_487_500
    # two heaps: at most three heap steps per add, each at most 15 levels deep at 25,000 numbers
    import math
    assert math.ceil(math.log2(25_000)) == 15 and 25_000 * 3 * 15 == 1_125_000


# ---------- edge cases ----------
def test_single_number():
    for cls in ALL:
        assert run(cls, [("add", 42), ("find",)]) == [42]


def test_limits_and_negatives():
    ops = [("add", -100_000), ("find",), ("add", 100_000), ("find",), ("add", -100_000), ("find",)]
    for cls in RUNGS:
        assert run(cls, ops) == [-100_000, 0, -100_000], cls.__name__


def test_all_equal():
    ops = [("add", 5)] * 7 + [("find",)] + [("add", 5), ("find",)]
    for cls in ALL:
        assert run(cls, ops) == [5, 5], cls.__name__


def test_even_count_is_a_decimal():
    for cls in ALL:
        assert run(cls, [("add", 0), ("add", 1), ("find",)]) == [0.5]


def test_repeated_finds():
    ops = [("add", 3), ("find",), ("find",), ("add", 9), ("find",), ("find",)]
    for cls in ALL:
        assert run(cls, ops) == [3, 3, 6, 6]


def test_sorted_and_reversed_streams():
    for stream in (list(range(-20, 21)), list(range(20, -21, -1))):
        ops = [x for v in stream for x in (("add", v), ("find",))]
        for cls in RUNGS:
            assert run(cls, ops) == brute(ops), cls.__name__


# ---------- random cases against the brute force ----------
def random_ops(rnd, lo, hi):
    ops = [("add", rnd.randint(lo, hi))]
    for _ in range(rnd.randint(0, 60)):
        ops.append(("add", rnd.randint(lo, hi)) if rnd.random() < 0.6 else ("find",))
    return ops


@pytest.mark.parametrize("seed", range(5))
def test_random_full_range(seed):
    rnd = random.Random(seed)
    for _ in range(400):
        lo, hi = rnd.choice([(-100_000, 100_000), (-5, 5), (0, 2)])
        ops = random_ops(rnd, lo, hi)
        want = brute(ops)
        for cls in RUNGS:
            assert close(run(cls, ops), want), (cls.__name__, ops)


@pytest.mark.parametrize("seed", range(3))
def test_random_counts(seed):
    rnd = random.Random(100 + seed)
    for _ in range(400):
        ops = random_ops(rnd, 0, rnd.choice([3, 100]))
        want = brute(ops)
        assert close(run(MedianFinderCounts, ops), want), ops
        assert close(run(MedianFinder, ops), want), ops


def test_sizes_only_is_wrong_somewhere():
    rnd = random.Random(1)
    wrong = 0
    for _ in range(200):
        ops = random_ops(rnd, -9, 9)
        wrong += not close(run(MedianFinderSizesOnly, ops), brute(ops))
    assert wrong > 50

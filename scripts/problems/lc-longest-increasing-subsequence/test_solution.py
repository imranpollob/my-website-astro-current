import random

import pytest

from solution import (bisect_probes, lis_memo, lis_plain, lis_subsets, lis_table, lis_tails,
                      lis_tails_wrong, plain_calls, table_trace, tails_trace)

RUNGS = [lis_subsets, lis_plain, lis_memo, lis_table, lis_tails]
FAST = [lis_memo, lis_table, lis_tails]
EX = [6, 2, 5, 1, 7, 4, 8, 3]


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([10, 9, 2, 5, 3, 7, 101, 18], 4), ([0, 1, 0, 3, 2, 3], 4), ([7, 7, 7, 7, 7, 7, 7], 1)])
def test_official(nums, want):
    for f in RUNGS:
        assert f(nums) == want, f.__name__


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f(EX) == 4


def test_problem_card_picks():
    # the climb shown on the problem card: 2, 5, 7, 8 at positions 1, 2, 4, 6
    picks = [1, 2, 4, 6]
    vals = [EX[i] for i in picks]
    assert vals == [2, 5, 7, 8] and all(a < b for a, b in zip(vals, vals[1:]))
    assert picks == sorted(picks)


def test_equal_and_descending_card():
    for f in RUNGS:
        assert f([4, 4, 4]) == 1
        assert f([5, 4, 3, 2]) == 1
        assert f([4, 4, 5]) == 2


def test_not_adjacent():
    for f in RUNGS:
        assert f([1, 9, 2, 8, 3]) == 3  # 1, 2, 3 skips over 9 and 8


def test_single_and_pair():
    for f in RUNGS:
        assert f([5]) == 1
        assert f([1, 2]) == 2
        assert f([2, 1]) == 1


def test_negatives():
    for f in RUNGS:
        assert f([-3, -5, -1, -4, 0]) == 3  # -5, -4, 0 or -3, -1, 0
        assert f([-10000, 10000]) == 2


# ---------- the traces the walks show ----------
def test_table_walk_trace():
    dp, steps = table_trace(EX)
    assert dp == [1, 1, 2, 1, 3, 2, 4, 2]
    assert max(dp) == 4 and dp[-1] == 2  # the answer is the biggest cell, not the last
    reads = {i: [(j, v) for j, v, _ in r] for i, r, _, _ in steps}
    assert reads == {0: [], 1: [], 2: [(1, 2)], 3: [], 4: [(0, 6), (1, 2), (2, 5), (3, 1)],
                     5: [(1, 2), (3, 1)], 6: [(0, 6), (1, 2), (2, 5), (3, 1), (4, 7), (5, 4)],
                     7: [(1, 2), (3, 1)]}
    win = {i: w for i, _, w, _ in steps}
    assert win == {0: None, 1: None, 2: 1, 3: None, 4: 2, 5: 1, 6: 4, 7: 1}
    # 8 reads six cells: best is cell of 7 (value 3), plus one
    assert [d for _, _, d in steps[6][1]] == [1, 1, 2, 1, 3, 2]
    # 0 + 0 + 1 + 0 + 4 + 2 + 6 + 2 = 15 comparisons that pass; total pairs 28
    assert sum(len(r) for _, r, _, _ in steps) == 15
    assert 8 * 7 // 2 == 28


def test_plain_call_counts():
    count = plain_calls(EX)
    assert count == [4, 11, 4, 7, 2, 2, 1, 1]
    assert sum(count) == 32
    # ascending numbers are the worst case: ends_at(i) makes 2**i calls in all
    def calls(n):
        t = []
        for i in range(n):
            t.append(1 + sum(t[:i]))
        return sum(t)
    assert calls(8) == 255 and calls(30) == 2**30 - 1 == 1_073_741_823
    assert sum(plain_calls(list(range(10)))) == 2**10 - 1


def test_subset_counts():
    assert 2**8 == 256
    assert 2**20 == 1_048_576
    assert len(str(2**2500)) == 753


def test_tails_walk_trace():
    steps = tails_trace(EX)
    assert [(x, i, act, after) for x, _, i, act, after in steps] == [
        (6, 0, "append", [6]), (2, 0, "replace", [2]), (5, 1, "append", [2, 5]),
        (1, 0, "replace", [1, 5]), (7, 2, "append", [1, 5, 7]), (4, 1, "replace", [1, 4, 7]),
        (8, 3, "append", [1, 4, 7, 8]), (3, 1, "replace", [1, 3, 7, 8])]
    # the final row is not a real climb: 3 comes after 8 in the input
    assert steps[-1][4] == [1, 3, 7, 8]
    assert EX.index(3) > EX.index(8)
    assert len(steps[-1][4]) == 4


def test_bisect_probes():
    assert bisect_probes([1, 5, 7], 4) == ([1, 0], 1)
    assert bisect_probes([1, 4, 7], 8) == ([1, 2], 3)
    assert bisect_probes([1, 4, 7, 8], 3) == ([2, 1, 0], 1)
    # tails stays sorted at every step
    for _, _, _, _, after in tails_trace(EX):
        assert after == sorted(after) and len(set(after)) == len(after)


def test_tails_wrong_on_equal():
    assert lis_tails_wrong([7, 7, 7]) == 3
    assert lis_tails([7, 7, 7]) == 1
    assert lis_tails_wrong(EX) == 4  # fine when nothing repeats
    assert lis_tails_wrong([4, 4, 5]) == 3 and lis_tails([4, 4, 5]) == 2


# ---------- limits ----------
def test_limits():
    n = 2500
    asc = list(range(n))
    assert lis_table(asc) == lis_tails(asc) == n
    assert lis_table(asc[::-1]) == lis_tails(asc[::-1]) == 1
    assert lis_table([7] * n) == lis_tails([7] * n) == 1
    assert lis_memo(asc) == n
    assert n * (n - 1) // 2 == 3_123_750
    assert n * 12 == 30_000 and 2 ** 12 > n
    # at most twelve probes per number, even with a full row of 2500
    assert max(len(bisect_probes(asc, x)[0]) for x in (-1, 0, 1249, 2499, 2500)) <= 12


def test_extreme_values():
    nums = [10_000, -10_000, 0, 10_000, -10_000, 5]
    for f in RUNGS:
        assert f(nums) == 3  # -10000, 0, 5 or -10000, 0, 10000


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(300)
    for _ in range(1500):
        n = rng.randint(1, 11)
        hi = rng.choice([3, 6, 12, 40])
        nums = [rng.randint(-hi, hi) for _ in range(n)]
        want = lis_subsets(nums)
        for f in RUNGS:
            assert f(nums) == want, (f.__name__, nums)


def test_random_bigger_fast_rungs():
    rng = random.Random(9)
    for _ in range(300):
        n = rng.randint(1, 250)
        hi = rng.choice([5, 50, 10_000])
        nums = [rng.randint(-hi, hi) for _ in range(n)]
        want = lis_table(nums)
        assert lis_tails(nums) == want == lis_memo(nums)
        assert max(table_trace(nums)[0]) == want
    for _ in range(40):
        nums = [rng.randint(-10_000, 10_000) for _ in range(rng.randint(1, 60))]
        assert lis_plain(nums) == lis_table(nums) if len(nums) < 25 else True


def test_wrong_version_really_wrong_sometimes():
    rng = random.Random(4)
    wrong = sum(lis_tails_wrong(n) != lis_table(n) for n in ([rng.randint(0, 4) for _ in range(8)] for _ in range(300)))
    assert wrong > 50

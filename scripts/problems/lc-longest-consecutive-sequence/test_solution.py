import math
import random

from solution import (count_set_lookups, count_set_lookups_over_list, longest_consecutive, longest_naive,
                      longest_sorted, longest_sorted_bug, trace_naive, trace_set, trace_sorted)

RUNGS = [longest_naive, longest_sorted, longest_consecutive]
OURS = [15, 4, 9, 14, 3, 16, 5, 13]


def brute(nums):
    """Straight from the statement: the longest run of values v, v+1, ..., v+k-1 that all appear."""
    vals = set(nums)
    best = 0
    for v in vals:
        k = 0
        while v + k in vals:
            k += 1
        best = max(best, k)
    return best


def check(nums, want):
    for f in RUNGS:
        assert f(list(nums)) == want, (f.__name__, nums)
    assert brute(nums) == want
    return want


def test_official_examples():
    assert check([100, 4, 200, 1, 3, 2], 4)
    assert check([0, 3, 7, 2, 5, 8, 4, 6, 0, 1], 9)
    assert check([1, 0, 1, 2], 3)


def test_our_example():
    assert check(OURS, 4) == 4


def test_edge_cases():
    check([], 0)
    check([7], 1)
    check([4, 4, 4], 1)
    check([5, 9], 1)
    check([5, 6], 2)
    check([2, 3, 3, 4], 3)
    check([-2, -1, 0, 1], 4)
    check([10 ** 9, 10 ** 9 - 1, -10 ** 9, -10 ** 9 + 1, -10 ** 9 + 2], 3)
    check([1, 2, 4, 5, 6, 8], 3)
    check([3, 2, 1], 3)             # a run listed backwards
    check([1, 3, 5, 7], 1)          # no two numbers are neighbours


def test_duplicate_bug():
    assert longest_sorted_bug([2, 3, 3, 4]) == 2          # the repeat breaks the run
    assert longest_consecutive([2, 3, 3, 4]) == 3
    assert longest_sorted_bug([4, 4, 4]) == 1
    assert longest_sorted_bug(OURS) == 4                  # fine without repeats


def test_naive_trace():
    ev = trace_naive(OURS)
    assert [(x, n) for x, _, n in ev] == [(15, 2), (4, 2), (9, 1), (14, 3), (3, 3), (16, 1), (5, 1), (13, 4)]
    assert ev[0][1] == [(16, True), (17, False)]
    assert ev[3][1] == [(15, True), (16, True), (17, False)]
    assert ev[7][1] == [(14, True), (15, True), (16, True), (17, False)]
    assert ev[2][1] == [(10, False)]
    assert sum(len(looks) for _, looks, _ in ev) == 17
    assert max(n for _, _, n in ev) == 4


def test_sorted_trace():
    ev = trace_sorted(OURS)
    assert ev == [(3, 1, 1), (4, 2, 2), (5, 3, 3), (9, 1, 3), (13, 1, 3), (14, 2, 3), (15, 3, 3), (16, 4, 4)]


def test_set_trace():
    ev = trace_set(OURS)
    assert ev == [
        (15, False, [], 0), (4, False, [], 0), (9, True, [9], 1), (14, False, [], 1),
        (3, True, [3, 4, 5], 3), (16, False, [], 3), (5, False, [], 3), (13, True, [13, 14, 15, 16], 4),
    ]
    # three fronts, and the three chains hold every number exactly once between them
    fronts = [e for e in ev if e[1]]
    assert len(fronts) == 3
    assert sorted(v for e in fronts for v in e[2]) == sorted(set(OURS))


def test_cost_numbers():
    n = 100_000
    assert round(n * math.log2(n)) == 1_660_964          # about 1.7 million
    assert n ** 3 == 10 ** 15


def test_set_lookups_are_linear():
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(1, 60)
        nums = [rng.randint(-20, 40) for _ in range(n)]
        assert count_set_lookups(nums) <= 3 * len(set(nums))   # one front test each, plus one check per number counted and per front
    nums = list(range(100_000))
    assert count_set_lookups(nums) <= 3 * 100_000
    assert longest_consecutive(nums) == 100_000


def test_loop_over_list_is_quadratic_with_repeats():
    nums = [0] * 1000 + list(range(1, 1001))
    assert count_set_lookups(nums) <= 3 * 1001
    assert count_set_lookups_over_list(nums) > 1000 * 1000
    assert longest_consecutive(nums) == 1001


def test_long_input():
    n = 100_000
    nums = list(range(n))
    random.Random(5).shuffle(nums)
    assert longest_consecutive(nums) == n
    assert longest_sorted(nums) == n
    nums = [3 * i for i in range(n)]
    assert longest_consecutive(nums) == 1
    assert longest_longest_naive_small()


def longest_longest_naive_small():
    nums = list(range(300))
    random.Random(6).shuffle(nums)
    return longest_naive(nums) == 300


def test_random_against_brute():
    rng = random.Random(1)
    reps = 0
    for _ in range(4000):
        n = rng.randint(0, 14)
        lo, hi = rng.choice([(-5, 5), (0, 12), (-20, 20), (-10 ** 9, 10 ** 9)])
        nums = [rng.randint(lo, hi) for _ in range(n)]
        want = brute(nums)
        for f in RUNGS:
            assert f(list(nums)) == want, (f.__name__, nums)
        # traces agree with the functions
        if nums:
            assert max(n for _, _, n in trace_naive(nums)) == want
            assert trace_sorted(nums)[-1][2] == want
            assert trace_set(nums)[-1][3] == want
        reps += len(set(nums)) < len(nums)
    assert reps > 500   # repeated numbers are well exercised


def test_random_runs():
    # lists built from runs, so long consecutive stretches really occur
    rng = random.Random(2)
    for _ in range(1500):
        nums = []
        for _ in range(rng.randint(1, 4)):
            s = rng.randint(-30, 30)
            nums += list(range(s, s + rng.randint(1, 8)))
        nums += [rng.choice(nums) for _ in range(rng.randint(0, 4))]
        rng.shuffle(nums)
        want = brute(nums)
        for f in RUNGS:
            assert f(list(nums)) == want, (f.__name__, nums)


def naive_comparisons(nums):
    """Element comparisons made by longest_naive, counting each 'in list' scan."""
    total = 0
    for x in nums:
        n = 1
        while True:
            want = x + n
            hit = nums.index(want) + 1 if want in nums else len(nums)
            total += hit
            if want not in nums:
                break
            n += 1
    return total


def test_naive_grows_like_n_cubed():
    # one long run, in order: doubling n multiplies the work by about eight
    a = naive_comparisons(list(range(40)))
    b = naive_comparisons(list(range(80)))
    assert 6 < b / a < 10

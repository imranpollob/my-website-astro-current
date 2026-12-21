import itertools
import random

from solution import (max_subarray, max_subarray_cubic, max_subarray_running, max_subarray_skip_bug,
                      max_subarray_zero_bug, trace_greedy, trace_stretches)

RUNGS = [max_subarray_cubic, max_subarray_running, max_subarray]
OURS = [-3, 2, -5, 3, 4, -2, 6, -8]


def spec(nums):
    # straight from the statement: a non-empty run of neighbours; return the largest sum
    return max(sum(nums[i:j]) for i, j in itertools.combinations(range(len(nums) + 1), 2))


def check(nums):
    want = spec(nums)
    for f in RUNGS:
        assert f(list(nums)) == want, (f.__name__, nums)
    return want


def test_official_examples():
    assert check([-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6
    assert check([1]) == 1
    assert check([5, 4, -1, 7, 8]) == 23


def test_our_example():
    assert check(OURS) == 11
    assert sum(OURS[3:7]) == 11            # the best stretch is 3, 4, -2, 6
    assert 3 + 4 + 6 == 13                 # skipping the -2 would give 13, but that is not a stretch
    assert sum(OURS[0:7]) == 5             # cut the front -3, 2, -5 (total -6) ...
    assert sum(OURS[0:3]) == -6
    assert sum(OURS[0:7]) - sum(OURS[0:3]) == 11   # ... and the total rises from 5 to 11


def test_edge_cases():
    assert check([1]) == 1
    assert check([-1]) == -1
    assert check([0]) == 0
    assert check([-4, -2, -7]) == -2       # all negative: the least bad single number
    assert check([-2, -1]) == -1
    assert check([3, 2, 1]) == 6           # all positive: everything
    assert check([0, 0, 0]) == 0
    assert check([-1, 0, -1]) == 0
    assert check([2, -1, 2]) == 3          # a negative in the middle is worth keeping
    assert check([2, -3, 2]) == 2
    assert check([1, -1, 1]) == 1
    assert check([-10 ** 4, 10 ** 4]) == 10 ** 4
    assert check([10 ** 4, -10 ** 4, 10 ** 4]) == 10 ** 4
    assert check([10 ** 4, -1, 10 ** 4]) == 2 * 10 ** 4 - 1


def test_zero_bug():
    assert max_subarray_zero_bug([-4, -2, -7]) == 0 and max_subarray([-4, -2, -7]) == -2
    assert max_subarray_zero_bug([-1]) == 0 and max_subarray([-1]) == -1
    assert max_subarray_zero_bug(OURS) == max_subarray(OURS) == 11   # fine when some number is positive


def test_skip_bug():
    assert max_subarray_skip_bug(OURS) == 15 and max_subarray(OURS) == 11
    assert max_subarray_skip_bug([-4, -2, -7]) == -2   # only the all-negative case happens to agree


def test_rules_numbers():
    n = 100_000
    assert n * (n + 1) // 2 == 5_000_050_000                      # stretches: about five billion
    assert n * (n + 1) * (n + 2) // 6 == 166_671_666_700_000      # adds from scratch: about 167 trillion
    assert len(trace_stretches(OURS)) == 36                       # eight numbers, thirty six stretches
    assert 8 * 9 * 10 // 6 == 120                                 # adds from scratch for eight numbers
    assert n * 10 ** 4 <= 2 ** 31 - 1                             # the biggest total fits in 32 bits


def test_stretch_trace():
    ev = trace_stretches(OURS)
    assert ev[:8] == [(0, 0, -3), (0, 1, -1), (0, 2, -6), (0, 3, -3), (0, 4, 1), (0, 5, -1), (0, 6, 5), (0, 7, -3)]
    assert ev[8:15] == [(1, 1, 2), (1, 2, -3), (1, 3, 0), (1, 4, 4), (1, 5, 2), (1, 6, 8), (1, 7, 0)]
    start3 = [e for e in ev if e[0] == 3]
    assert start3 == [(3, 3, 3), (3, 4, 7), (3, 5, 5), (3, 6, 11), (3, 7, 3)]
    assert max(t for _, _, t in ev) == 11
    assert [e for e in ev if e[2] == 11] == [(3, 6, 11)]
    # start 0 and start 1 walk the same numbers again: the end 6 total differs by exactly the front 'minus three'
    assert dict(((s, e), t) for s, e, t in ev)[(0, 6)] - dict(((s, e), t) for s, e, t in ev)[(1, 6)] == OURS[0] == -3


def test_greedy_trace():
    assert trace_greedy(OURS) == [
        (0, 0, False, -3, -3, 0),
        (1, -3, True, 2, 2, 1),
        (2, 2, False, -3, 2, 1),
        (3, -3, True, 3, 3, 3),
        (4, 3, False, 7, 7, 3),
        (5, 7, False, 5, 7, 3),
        (6, 5, False, 11, 11, 3),
        (7, 11, False, 3, 11, 3),
    ]


def test_total_is_best_stretch_ending_here():
    rng = random.Random(7)
    for _ in range(500):
        p = [rng.randint(-9, 9) for _ in range(rng.randint(1, 12))]
        for i, before, dropped, total, best, start in trace_greedy(p):
            assert total == max(sum(p[s:i + 1]) for s in range(i + 1))
            assert best == max(sum(p[s:e + 1]) for s in range(i + 1) for e in range(s, i + 1))
            assert total == sum(p[start:i + 1])
            assert dropped == (before < 0)


def test_negative_prefix_never_helps():
    # no best stretch has a front part with a negative total: cutting it only raises the sum
    rng = random.Random(3)
    for _ in range(500):
        p = [rng.randint(-9, 9) for _ in range(rng.randint(2, 10))]
        for s in range(len(p)):
            for e in range(s, len(p)):
                for cut in range(s + 1, e + 1):
                    if sum(p[s:cut]) < 0:
                        assert sum(p[cut:e + 1]) > sum(p[s:e + 1])


def random_nums(rng):
    n = rng.randint(1, 12)
    lo, hi = rng.choice([(-3, 3), (-9, 9), (-9, 2), (-2, 9), (-10 ** 4, 10 ** 4), (-5, -1), (0, 4)])
    return [rng.randint(lo, hi) for _ in range(n)]


def test_random_against_brute():
    rng = random.Random(1)
    neg = 0
    for _ in range(4000):
        p = random_nums(rng)
        neg += check(p) < 0
    assert neg > 100   # all-negative inputs are well exercised


def test_random_bugs_differ_somewhere():
    rng = random.Random(5)
    zero_wrong = skip_wrong = 0
    for _ in range(2000):
        p = random_nums(rng)
        zero_wrong += max_subarray_zero_bug(p) != spec(p)
        skip_wrong += max_subarray_skip_bug(p) != spec(p)
    assert zero_wrong > 50 and skip_wrong > 50


def test_long_input():
    n = 100_000
    assert max_subarray([-1] * n) == -1
    assert max_subarray([10 ** 4] * n) == n * 10 ** 4
    p = [-10 ** 4] * n
    p[40_000:40_005] = [10 ** 4, -1, 10 ** 4, -1, 10 ** 4]
    assert max_subarray(p) == 3 * 10 ** 4 - 2
    rng = random.Random(9)
    q = [rng.randint(-10 ** 4, 10 ** 4) for _ in range(300)]
    assert max_subarray_running(q) == max_subarray(q)
    assert max_subarray_cubic(q[:60]) == max_subarray(q[:60])

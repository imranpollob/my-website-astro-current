import os
import random
import sys
from bisect import bisect_left, bisect_right
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (  # noqa: E402
    trace, trace_binary, trace_brute, two_sum, two_sum_binary, two_sum_brute, zero_based_bug,
)

EX = [-3, 0, 3, 5, 11, 15, 19]  # the short's example
T = 14
RUNGS = [two_sum_brute, two_sum_binary, two_sum]
N_MAX = 30_000
# the long list on the cost cards: the only pair is the last two numbers
WORST = [-1000] * (N_MAX - 2) + [0, 1]
WORST_T = 1


def pairs_hitting(a, t):
    return [(i, j) for i, j in combinations(range(len(a)), 2) if a[i] + a[j] == t]


def count_pairs(a, t):
    """How many sums the every-pair rung makes."""
    return len(trace_brute(a, t))


def count_looks(a, t):
    return sum(len(e[2]) for e in trace_binary(a, t))


def count_sums(a, t):
    return len(trace(a, t))


def test_official_examples():
    for f in RUNGS:
        assert f([2, 7, 11, 15], 9) == [1, 2]
        assert f([2, 3, 4], 6) == [1, 3]
        assert f([-1, 0], -1) == [1, 2]


def test_our_example():
    assert EX == sorted(EX) and len(EX) == 7
    assert pairs_hitting(EX, T) == [(2, 4)]  # exactly one pair
    for f in RUNGS:
        assert f(EX, T) == [3, 5]
    # the problem card: two tries that miss, then the pair
    assert (-3 + 15, 0 + 19, 3 + 11) == (12, 19, 14)
    # the partner card
    assert [T - v for v in (-3, 0, 3)] == [17, 14, 11]
    assert 17 not in EX and 14 not in EX and 11 in EX


def test_pair_table_rises():
    # the Think first card and the quiz: sums grow to the right and downwards
    n = len(EX)
    for i, j in combinations(range(n), 2):
        if j + 1 < n:
            assert EX[i] + EX[j + 1] > EX[i] + EX[j]
        if i + 1 < j:
            assert EX[i + 1] + EX[j] > EX[i] + EX[j]


def test_brute_trace():
    tr = trace_brute(EX, T)
    assert len(tr) == 13 and tr[-1] == (2, 4, 14)
    assert [s for _, _, s in tr[:6]] == [-3, 0, 2, 8, 12, 16]
    assert [s for _, _, s in tr[6:11]] == [3, 5, 11, 15, 19]  # row of 0: 19 added after 15 already passed 14
    assert [s for _, _, s in tr[11:]] == [8, 14]
    assert 7 * 6 // 2 == 21


def test_binary_trace():
    assert trace_binary(EX, T) == [
        (0, 17, [(1, 6, 3), (4, 6, 5), (6, 6, 6)], None),
        (1, 14, [(2, 6, 4), (5, 6, 5)], None),
        (2, 11, [(3, 6, 4)], 4),
    ]
    assert [EX[m] for e in trace_binary(EX, T) for _, _, m in e[2]] == [5, 15, 19, 11, 15, 11]
    assert count_looks(EX, T) == 6


def test_walk_trace():
    assert trace(EX, T) == [
        (0, 6, 16, "right"),
        (0, 5, 12, "left"),
        (1, 5, 15, "right"),
        (1, 4, 11, "left"),
        (2, 4, 14, "found"),
    ]


def ruled_out_by_step(a, t):
    """For each sum of the walk, the pairs it rules out that were still open (not counting the pair itself)."""
    open_pairs = set(combinations(range(len(a)), 2))
    out = []
    for left, right, total, move in trace(a, t):
        open_pairs.discard((left, right))
        if move == "right":
            gone = {p for p in open_pairs if p[1] == right}
            assert all(a[i] + a[j] >= total > t for i, j in gone)
        elif move == "left":
            gone = {p for p in open_pairs if p[0] == left}
            assert all(a[i] + a[j] <= total < t for i, j in gone)
        else:
            gone = set()
        open_pairs -= gone
        out.append(sorted(gone))
    return out, sorted(open_pairs)


def test_why_it_works_numbers():
    out, never = ruled_out_by_step(EX, T)
    assert [len(g) for g in out] == [5, 4, 3, 2, 0]
    assert never == [(2, 3), (3, 4)]  # never needed: the answer was found first
    assert 5 + sum(len(g) for g in out) + len(never) == 21
    # step one: 19's column; step two: -3's row
    assert [EX[i] + 19 for i in range(6)] == [16, 19, 22, 24, 30, 34]
    assert [-3 + EX[j] for j in range(1, 6)] == [-3, 0, 2, 8, 12]


def test_zero_based_bug():
    assert zero_based_bug(EX, T) == [2, 4]
    assert [EX[2], EX[4]] == [3, 11] and two_sum(EX, T) == [3, 5]


def test_cost_numbers():
    assert N_MAX * (N_MAX - 1) // 2 == 449_985_000
    # the pair formula against counted runs on small lists of the same shape
    for n in range(2, 60):
        a = [-1000] * (n - 2) + [0, 1]
        assert count_pairs(a, 1) == n * (n - 1) // 2
        assert count_sums(a, 1) == n - 1
    assert pairs_hitting([-1000] * 50 + [0, 1], 1) == [(50, 51)]
    assert len(WORST) == N_MAX and WORST == sorted(WORST)
    assert sum(v == 0 for v in WORST) == 1 and sum(v == 1 for v in WORST) == 1
    for f in (two_sum_binary, two_sum):
        assert f(WORST, WORST_T) == [N_MAX - 1, N_MAX]
    assert count_looks(WORST, WORST_T) == 417_233
    assert count_sums(WORST, WORST_T) == 29_999
    # no search on 30,000 numbers takes more than 15 looks
    assert max(len(e[2]) for e in trace_binary(WORST, WORST_T)) == 15
    assert (N_MAX - 1).bit_length() == 15


def random_case(rng, max_n=14):
    """A sorted list and a target with exactly one pair, as the problem promises."""
    while True:
        n = rng.randint(2, max_n)
        hi = rng.choice([3, 8, 30, 1000])
        a = sorted(rng.randint(-hi, hi) for _ in range(n))
        i, j = rng.sample(range(n), 2)
        t = a[i] + a[j]
        if -1000 <= t <= 1000 and len(pairs_hitting(a, t)) == 1:
            return a, t


def test_random_against_brute():
    rng = random.Random(167)
    dups = 0
    for _ in range(6000):
        a, t = random_case(rng)
        before = list(a)
        exp = two_sum_brute(a, t)
        assert exp == [p + 1 for p in pairs_hitting(a, t)[0]]
        assert two_sum_binary(a, t) == exp
        assert two_sum(a, t) == exp
        assert a == before
        dups += len(set(a)) < len(a)
        ruled_out_by_step(a, t)  # the asserts inside check every crossed-out pair
    assert dups > 500


def test_long_random_lists():
    rng = random.Random(9)
    for _ in range(20):
        a = sorted(rng.sample(range(-1000, 1001), 400))
        for _ in range(50):
            i, j = rng.sample(range(400), 2)
            t = a[i] + a[j]
            if len(pairs_hitting(a, t)) == 1:
                lo, hi = min(i, j), max(i, j)
                assert two_sum(a, t) == two_sum_binary(a, t) == [lo + 1, hi + 1]
                assert bisect_left(a, a[hi]) == hi == bisect_right(a, a[hi]) - 1
                break


def test_edges():
    for f in RUNGS:
        assert f([-1000, 1000], 0) == [1, 2]
        assert f([5, 5], 10) == [1, 2]  # equal values in two places
        assert f([1, 7, 7, 9], 14) == [2, 3]
        assert f([-5, -4, -3], -9) == [1, 2]
        assert f([1, 2, 3, 4, 5], 9) == [4, 5]
        assert f([1, 2, 3, 4, 5], 3) == [1, 2]

import os
import random
import sys
from math import inf
from statistics import median as stat_median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import median, median_bug, median_count, median_merge, trace_cut, trace_merge  # noqa: E402

RUNGS = [median_merge, median_count, median]
A, B = [3, 8, 14, 23, 31], [5, 10, 12, 17, 19, 26, 40]


def brute(a, b):
    return stat_median(sorted(a + b))


def check(a, b, want):
    assert brute(a, b) == want
    for f in RUNGS:
        assert f(a, b) == want, f.__name__
        assert f(b, a) == want, f.__name__


def test_official_examples():
    check([1, 3], [2], 2.0)
    check([1, 2], [3, 4], 2.5)


def test_examples_on_the_cards():
    check(A, B, 15.5)
    check([6, 13], [2, 9, 20], 9)
    check([6, 13], [2, 9, 20, 24], 11)
    check([7, 11], [15, 18, 22, 30], 16.5)
    check([27], [3, 9, 16, 22, 34], 19)


def test_edge_cases():
    check([], [5], 5)
    check([], [5, 8], 6.5)
    check([4, 4, 4], [4, 4], 4)
    check([-9, -3], [-7, -1, 0], -3)
    check([1, 2, 3], [7, 8, 9, 10], 7)
    check([-10**6], [10**6], 0)


def test_random_against_brute_force():
    rng = random.Random(4)
    for _ in range(5000):
        span = rng.choice([3, 20, 10**6])
        m, n = rng.randint(0, 14), rng.randint(0, 14)
        if m + n == 0:
            continue
        a = sorted(rng.randint(-span, span) for _ in range(m))
        b = sorted(rng.randint(-span, span) for _ in range(n))
        a0, b0 = a[:], b[:]
        want = brute(a, b)
        for f in RUNGS:
            assert f(a, b) == want, (f.__name__, a, b)
        assert (a, b) == (a0, b0)


def test_merge_trace():
    st = trace_merge(A, B)
    assert [v for _, _, v in st] == [3, 5, 8, 10, 12, 14, 17, 19, 23, 26, 31, 40]
    assert "".join(s for s, _, _ in st) == "abab" "babb" "abab"
    # stopping at the middle takes seven of the twelve steps, and the last two are 14 and 17
    assert [v for _, _, v in st[:7]][-2:] == [14, 17]


def test_cut_trace():
    assert trace_cut(A, B) == [
        (0, 5, 2, 4, 8, 14, 17, 19, "right"),
        (3, 5, 4, 2, 23, 31, 10, 12, "left"),
        (3, 3, 3, 3, 14, 23, 12, 17, "fits"),
    ]


def test_odd_and_end_traces():
    assert trace_cut([6, 13], [2, 9, 20]) == [(0, 2, 1, 2, 6, 13, 9, 20, "fits")]
    assert trace_cut([7, 11], [15, 18, 22, 30]) == [
        (0, 2, 1, 2, 7, 11, 18, 22, "right"),
        (2, 2, 2, 1, 11, inf, 15, 18, "fits"),
    ]


def test_not_swapping_gives_a_wrong_answer():
    long, short = [3, 9, 16, 22, 34], [27]
    assert median(long, short) == 19
    assert median_bug(long, short) == 24.5
    st = trace_cut(long, short, swap=False)
    assert [(s[2], s[3]) for s in st] == [(2, 1), (4, -1)]


def test_a_wrong_cut_only_gets_worse_further_out():
    """If a_left > b_right at a cut, every cut further right fails the same way (and mirrored)."""
    rng = random.Random(7)
    for _ in range(1500):
        m = rng.randint(1, 7)
        n = rng.randint(m, 10)
        a = sorted(rng.randint(0, 30) for _ in range(m))
        b = sorted(rng.randint(0, 30) for _ in range(n))
        half = (m + n + 1) // 2
        too_far = [i > 0 and half - i < n and a[i - 1] > b[half - i] for i in range(m + 1)]
        too_short = [half - i > 0 and i < m and b[half - i - 1] > a[i] for i in range(m + 1)]
        assert too_far == sorted(too_far)
        assert too_short == sorted(too_short, reverse=True)
        assert all(0 <= half - i <= n for i in range(m + 1))


def test_costs_at_the_limit():
    """Two lists of 1,000: 2,000 steps to merge, 1,001 to reach the middle, at most 10 cuts."""
    m = 1000
    a = list(range(m))
    assert len(trace_merge(a, a)) == 2000
    assert 2 * m // 2 + 1 == 1001
    worst = 0
    for s in range(-1001, 1002):                    # slide b past a: every cut place gets its turn
        worst = max(worst, len(trace_cut([2 * v for v in a], [2 * (v + s) + 1 for v in a])))
    assert worst == 10
    # no input can need more: ten halvings empty 1,001 places
    left, tries = m + 1, 0
    while left:
        left //= 2
        tries += 1
    assert tries == 10

import itertools
import random

import pytest

from solution import (row_trace, skips_zeros, target_sum, target_sum_plain, target_sum_totals, totals_trace,
                      tree_calls, winners)

RUNGS = [target_sum_plain, target_sum_totals, target_sum]
MAIN, TARGET = [1, 1, 2, 3], 1


def brute(nums, target):
    """Independent check: write out every expression."""
    return sum(sum(s * x for s, x in zip(signs, nums)) == target
               for signs in itertools.product((1, -1), repeat=len(nums)))


def check(nums, target, want):
    assert brute(nums, target) == want
    for f in RUNGS:
        assert f(list(nums), target) == want, (f.__name__, nums, target)


# ---------- official examples ----------
@pytest.mark.parametrize("nums, target, want", [([1, 1, 1, 1, 1], 3, 5), ([1], 1, 1)])
def test_official(nums, target, want):
    check(nums, target, want)


# ---------- our example ----------
def test_main_example():
    check(MAIN, TARGET, 3)
    assert winners(MAIN, TARGET) == [(1, 1, 1, -1), (1, -1, -1, 1), (-1, 1, -1, 1)]
    # every winner's plus group adds to four, minus group to three
    for signs in winners(MAIN, TARGET):
        assert sum(x for s, x in zip(signs, MAIN) if s > 0) == 4
        assert sum(x for s, x in zip(signs, MAIN) if s < 0) == 3


# ---------- edge cases ----------
@pytest.mark.parametrize("nums, target, want", [
    ([0], 0, 2), ([0], 1, 0), ([0, 0, 1], 1, 4), ([0, 0, 0], 0, 8), ([1], -1, 1), ([1], 2, 0),
    ([1], 0, 0), ([1, 1, 2, 3], -7, 1), ([1, 1, 2, 3], 7, 1), ([1, 1, 2, 3], -9, 0),
    ([1, 1, 2, 3], 9, 0), ([1, 1, 2, 3], 2, 0), ([1, 1, 2, 3], -1, 3), ([0, 5], -9, 0),
    ([1000], -1000, 1), ([100], -200, 0),
])
def test_edges(nums, target, want):
    check(nums, target, want)


def test_max_size():
    nums = [50] * 20
    assert target_sum(nums, 0) == target_sum_totals(nums, 0) == 184_756


# ---------- the traces the walks show ----------
def test_tree():
    calls = tree_calls(MAIN)
    assert len(calls) == 31
    leaves = [t for i, t, _ in calls if i == 4]
    assert len(leaves) == 16 and leaves.count(TARGET) == 3
    assert [t for i, t, _ in calls if i == 2] == [2, 0, 0, -2]
    zero = [s for i, t, s in calls if (i, t) == (2, 0)]
    assert zero == [(1, -1), (-1, 1)]
    under = lambda p: [t for i, t, s in calls if s[:2] == p and i > 2]
    assert under(zero[0]) == under(zero[1])


def test_totals_walk():
    levels = totals_trace(MAIN)
    assert [sorted(l.items()) for l in levels] == [
        [(0, 1)],
        [(-1, 1), (1, 1)],
        [(-2, 1), (0, 2), (2, 1)],
        [(-4, 1), (-2, 2), (0, 2), (2, 2), (4, 1)],
        [(-7, 1), (-5, 2), (-3, 2), (-1, 3), (1, 3), (3, 2), (5, 2), (7, 1)],
    ]


def test_row_walk():
    steps = row_trace(MAIN, TARGET)
    assert [r for _, _, r in steps] == [[1, 1, 0, 0, 0], [1, 2, 1, 0, 0], [1, 2, 2, 2, 1], [1, 2, 2, 3, 3]]
    assert steps[2][1] == [(4, 0, 1, 1), (3, 0, 2, 2), (2, 1, 1, 2)]
    assert steps[3][1] == [(4, 1, 2, 3), (3, 2, 1, 3)]


def test_zero_walk():
    steps = row_trace([0, 0, 1], 1)
    assert [r for _, _, r in steps] == [[2, 0], [4, 0], [4, 4]]
    assert skips_zeros([0, 0, 1], 1) == 1


# ---------- random ----------
def test_random():
    rng = random.Random(494)
    for _ in range(3000):
        nums = [rng.choice([0, 1, 2, 3, rng.randint(0, 20)]) for _ in range(rng.randint(1, 10))]
        total = sum(nums)
        target = rng.randint(-total - 3, total + 3)
        check(nums, target, brute(nums, target))

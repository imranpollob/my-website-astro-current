import itertools
import random

import pytest

from solution import (can_jump, can_jump_no_check, can_jump_plain, can_jump_table, plain_calls,
                      sweep_trace, table_checks, table_trace, worst_calls)

RUNGS = [can_jump_plain, can_jump_table, can_jump]


def brute(nums):
    """Independent check: breadth first over the cells you can stand on."""
    seen, todo = {0}, [0]
    while todo:
        i = todo.pop()
        for j in range(i + 1, min(len(nums) - 1, i + nums[i]) + 1):
            if j not in seen:
                seen.add(j)
                todo.append(j)
    return (len(nums) - 1) in seen


YES = [2, 3, 0, 1, 1, 2]
NO = [2, 3, 0, 1, 0, 2]


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([2, 3, 1, 1, 4], True), ([3, 2, 1, 0, 4], False)])
def test_official(nums, want):
    for f in RUNGS:
        assert f(nums) is want, f.__name__
    assert brute(nums) is want


# ---------- our examples ----------
def test_main_examples():
    for f in RUNGS:
        assert f(YES) is True
        assert f(NO) is False
    assert brute(YES) is True and brute(NO) is False


def test_one_cell_flips_the_answer():
    assert sum(a != b for a, b in zip(YES, NO)) == 1 and YES[4] == 1 and NO[4] == 0


def test_cover_path():
    # the animation hops 0 -> 1 -> 4 -> 5, each within its cell's number
    path = [0, 1, 4, 5]
    for a, b in zip(path, path[1:]):
        assert 1 <= b - a <= YES[a]


# ---------- edge cases ----------
@pytest.mark.parametrize("nums, want", [
    ([0], True), ([5], True), ([0, 1], False), ([1, 0], True), ([1, 1, 0], True),
    ([0, 0, 0], False), ([100000, 0, 0, 0], True), ([1, 0, 1], False), ([2, 0, 0], True),
    ([1] * 50, True), ([1] * 10 + [0] + [1] * 10, False),
])
def test_edges(nums, want):
    for f in RUNGS:
        assert f(nums) is want, (f.__name__, nums)


def test_longest_input_is_fast():
    n = 10_000
    assert can_jump([1] * n) is True
    assert can_jump([0] * n) is False
    assert can_jump([0] * (n - 1) + [0]) is False
    assert can_jump([n - 2 - i if i < n - 1 else 0 for i in range(n)]) is False
    assert can_jump_table([1] * n) is True


# ---------- the trees and tables the cards show ----------
def test_plain_tree_on_no():
    calls = plain_calls(NO)
    assert calls == [(0, 0), (1, 1), (2, 2), (3, 2), (4, 3), (4, 2), (2, 1)]
    assert [c for c, _ in calls].count(2) == 2 and [c for c, _ in calls].count(4) == 2


def test_plain_path_on_yes():
    assert [c for c, _ in plain_calls(YES)] == [0, 1, 2, 3, 4, 5]


def test_worst_calls():
    for n in range(3, 13):
        calls, nums = worst_calls(n)
        assert calls == 2 ** (n - 2) and can_jump_plain(nums) is False
    assert 2 ** 38 == 274_877_906_944


def test_table_on_yes():
    good, steps = table_trace(YES)
    assert good == [True, True, False, True, True, True]
    assert steps == [(5, [], None, True), (4, [5], 5, True), (3, [4], 4, True),
                     (2, [], None, False), (1, [2, 3], 3, True), (0, [1], 1, True)]


def test_table_on_no():
    good, steps = table_trace(NO)
    assert good == [False] * 5 + [True]
    assert steps[0] == (5, [], None, True)
    assert steps[-1] == (0, [1, 2], None, False)


def test_table_checks():
    assert table_checks(10_000) == 49_985_001
    # a no answer where every cell can reach all the cells up to the second to last
    for n in (6, 10, 40):
        nums = list(range(n - 2, -1, -1)) + [0]
        assert can_jump_table(nums) is False and can_jump(nums) is False
        _, steps = table_trace(nums)
        assert sum(len(looked) for _, looked, _, _ in steps) == table_checks(n)


def test_sweep_on_yes():
    assert sweep_trace(YES) == [(0, 0, 2, None), (1, 2, 4, None), (2, 4, 4, None), (3, 4, 4, None), (4, 4, 5, True)]


def test_sweep_on_no():
    assert sweep_trace(NO) == [(0, 0, 2, None), (1, 2, 4, None), (2, 4, 4, None), (3, 4, 4, None),
                               (4, 4, 4, None), (5, 4, 4, False)]


# ---------- the watch out ----------
def test_bug():
    bad = [1, 0, 0, 4, 1, 1]
    assert brute(bad) is False and can_jump(bad) is False
    assert can_jump_no_check(bad) is True  # reads cell 3 although nothing reaches it
    # it also fails on random inputs, so the check is needed
    rng = random.Random(7)
    diffs = 0
    for _ in range(300):
        nums = [rng.randint(0, 3) for _ in range(rng.randint(1, 8))]
        if can_jump_no_check(nums) != brute(nums):
            diffs += 1
    assert diffs > 0


# ---------- random: every rung against the brute force ----------
def test_random_small():
    rng = random.Random(55)
    for _ in range(2000):
        n = rng.randint(1, 12)
        hi = rng.choice([1, 2, 3, 5, 12])
        nums = [rng.randint(0, hi) for _ in range(n)]
        want = brute(nums)
        for f in RUNGS:
            assert f(nums) is want, (f.__name__, nums)


def test_random_zero_heavy():
    rng = random.Random(56)
    for _ in range(1500):
        n = rng.randint(1, 14)
        nums = [rng.choice([0, 0, 0, 1, 2, 3, 4]) for _ in range(n)]
        want = brute(nums)
        for f in RUNGS:
            assert f(nums) is want, (f.__name__, nums)


def test_random_exhaustive_short():
    for n in range(1, 6):
        for nums in itertools.product(range(0, 4), repeat=n):
            nums = list(nums)
            want = brute(nums)
            for f in RUNGS:
                assert f(nums) is want, (f.__name__, nums)


def test_random_large_fast_rungs():
    rng = random.Random(57)
    for _ in range(300):
        n = rng.randint(100, 400)
        nums = [rng.choice([0, 0, 1, 2, 3, 6]) for _ in range(n)]
        want = brute(nums)
        assert can_jump_table(nums) is want and can_jump(nums) is want

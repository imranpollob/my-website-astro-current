import itertools
import random

import pytest

from solution import (jump, jump_past_end, jump_path, jump_plain, jump_table, longest_jumps, plain_calls,
                      sweep_trace, table_looks, table_trace, worst_calls)

RUNGS = [jump_plain, jump_table, jump]

MAIN = [3, 2, 4, 1, 1, 3, 1, 2]
TREE = [2, 2, 1, 3]
BUG = [3, 1, 1, 1]


def brute(nums):
    """Independent check: breadth first search, one level per jump. None if the end is out of reach."""
    last = len(nums) - 1
    level, seen, k = [0], {0}, 0
    while level:
        if last in seen:
            return k
        nxt = []
        for i in level:
            for j in range(i + 1, min(last, i + nums[i]) + 1):
                if j not in seen:
                    seen.add(j)
                    nxt.append(j)
        level, k = nxt, k + 1
    return None


def valid_path(nums, path):
    return path[0] == 0 and path[-1] == len(nums) - 1 and all(1 <= b - a <= nums[a] for a, b in zip(path, path[1:]))


def check(nums):
    want = brute(nums)
    assert want is not None
    for f in RUNGS:
        assert f(nums) == want, (f.__name__, nums)
    p = jump_path(nums)
    assert valid_path(nums, p) and len(p) - 1 == want, (nums, p)


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([2, 3, 1, 1, 4], 2), ([2, 3, 0, 1, 4], 2)])
def test_official(nums, want):
    for f in RUNGS:
        assert f(nums) == want, f.__name__
    check(nums)


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f(MAIN) == 3
    check(MAIN)
    assert longest_jumps(MAIN) == [0, 3, 4, 5, 7]
    assert valid_path(MAIN, [0, 1, 3, 4, 5, 7])  # the slow path on the second card
    assert valid_path(MAIN, [0, 2, 5, 7])
    assert jump_path(MAIN) == [0, 2, 5, 7]


def test_landing_choice():
    # the quiz: from cell 0, cell 2 reaches farther than cell 3
    assert MAIN[0] == 3 and 2 + MAIN[2] == 6 and 3 + MAIN[3] == 4


# ---------- edge cases ----------
@pytest.mark.parametrize("nums, want", [([0], 0), ([7], 0), ([1, 0], 1), ([1000, 0], 1), ([1, 1, 1, 1], 3),
                                        ([2, 0, 1, 0], 2), ([2, 1, 1], 1), ([5, 0, 0, 0, 0, 0], 1)])
def test_edges(nums, want):
    for f in RUNGS:
        assert f(nums) == want, (f.__name__, nums)
    check(nums)


def test_past_end_bug():
    assert jump(BUG) == 1 and jump_past_end(BUG) == 2
    assert jump([0]) == 0 and jump_past_end([0]) == 1
    assert jump([2, 3, 1, 1, 4]) == 2


# ---------- the traces the walks show ----------
def test_tree_trace():
    calls = plain_calls(TREE)
    assert [c for c, _, _ in calls] == [0, 1, 2, 3, 3, 2, 3]
    assert [p for _, p, _ in calls] == [None, 0, 1, 2, 1, 0, 5]
    assert [a for _, _, a in calls] == [2, 1, 1, 0, 0, 1, 0]


def test_table_trace():
    best, steps = table_trace(MAIN)
    assert best == [3, 3, 2, 3, 2, 1, 1, 0]
    assert [(i, a) for i, _, a in steps] == [(7, 0), (6, 1), (5, 1), (4, 2), (3, 3), (2, 2), (1, 3), (0, 3)]
    assert steps[5][1] == [3, 4, 5, 6]


def test_sweep_trace():
    assert sweep_trace(MAIN) == [(0, 3, 1, 3), (1, 3, 1, 3), (2, 6, 1, 3), (3, 6, 2, 6),
                                 (4, 6, 2, 6), (5, 8, 2, 6), (6, 8, 3, 8)]


def test_runs_are_unbroken():
    # the fewest jumps to reach each cell never goes down from left to right
    from_start = [brute(MAIN[:i + 1]) for i in range(len(MAIN))]
    assert from_start == [0, 1, 1, 1, 2, 2, 2, 3]


# ---------- the numbers on the cost cards ----------
def test_worst_calls():
    for n in range(2, 16):
        assert worst_calls(n) == 2 ** (n - 1)
    assert f"{2 ** 39:,}" == "549,755,813,888"


def test_worst_looks():
    # ten thousand cells, each able to jump a thousand (the limit)
    nums = [1000] * 10_000
    assert table_looks(nums) == 9_499_500
    assert jump(nums) == 10
    assert len(sweep_trace(nums)) == 9_999


# ---------- random: every rung against the breadth first search ----------
def test_random():
    rng = random.Random(45)
    done = 0
    while done < 4000:
        n = rng.randint(1, 10)
        nums = [rng.choice([0, 1, 1, 2, 2, 3, 4, 6]) for _ in range(n)]
        if brute(nums) is None:
            continue
        check(nums)
        done += 1


def test_every_small_row():
    for n in range(1, 7):
        for nums in itertools.product(range(4), repeat=n):
            if brute(list(nums)) is not None:
                check(list(nums))


def test_long_rows():
    rng = random.Random(7)
    for _ in range(200):
        nums = [rng.randint(1, 30) for _ in range(rng.randint(50, 200))]
        want = brute(nums)
        assert jump(nums) == want == jump_table(nums) == len(jump_path(nums)) - 1

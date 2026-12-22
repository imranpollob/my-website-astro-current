import random

import pytest

from solution import (find_duplicate, find_duplicate_count, find_duplicate_pairs, path_from_zero,
                      trace_count, trace_pairs, trace_walks)

RUNGS = [find_duplicate_pairs, find_duplicate_count, find_duplicate]
MAIN = [5, 3, 4, 4, 6, 2, 1]   # the example the short walks
COPIES = [4, 1, 4, 4, 2]       # three copies, and a cell pointing to itself off the path

CASES = [
    ([1, 3, 4, 2, 2], 2),      # official 1
    ([3, 1, 3, 4, 2], 3),      # official 2
    ([3, 3, 3, 3, 3], 3),      # official 3
    ([1, 1], 1),               # smallest input
    ([2, 2, 2], 2),            # the repeat points to itself
    ([1, 2, 2], 2),
    (MAIN, 4),
    (COPIES, 4),
    ([2, 5, 9, 6, 9, 3, 8, 9, 7, 1], 9),
]


@pytest.mark.parametrize("solve", RUNGS)
@pytest.mark.parametrize("nums,want", CASES)
def test_cases(solve, nums, want):
    before = list(nums)
    assert solve(nums) == want
    assert nums == before      # the array is never changed


def make(rng):
    """A valid input: n + 1 numbers from 1..n, exactly one of them repeated."""
    n = rng.randint(1, 40)
    repeat = rng.randint(1, n)
    copies = rng.choice([2, 2, 2, rng.randint(2, n + 1)])
    others = rng.sample([v for v in range(1, n + 1) if v != repeat], n + 1 - copies)
    nums = others + [repeat] * copies
    rng.shuffle(nums)
    return nums, repeat


def test_random():
    rng = random.Random(287)
    for _ in range(20000):
        nums, want = make(rng)
        assert len(nums) >= 2 and all(1 <= x <= len(nums) - 1 for x in nums)
        for solve in RUNGS:
            assert solve(nums) == want, (solve.__name__, nums)
        tail, loop = path_from_zero(nums)
        assert tail[0] == 0 and loop[0] == want      # the loop starts at the repeated number
        first, second = trace_walks(nums)
        assert len(first) % len(loop) == 0           # slow's step count is whole laps
        assert len(second) == len(tail) <= len(first) <= len(nums) - 1


def test_walk_traces_shown_in_the_short():
    assert path_from_zero(MAIN) == ([0, 5, 2], [4, 6, 1, 3])
    first, second = trace_walks(MAIN)
    assert first == [(5, 2), (2, 6), (4, 3), (6, 6)]
    assert second == [(5, 1), (2, 3), (4, 4)]
    assert path_from_zero(COPIES) == ([0], [4, 2])
    assert trace_walks(COPIES) == ([(4, 2), (2, 2)], [(4, 4)])


def test_other_traces_shown_in_the_short():
    assert trace_count(MAIN) == [(1, 6, 3, 3), (4, 6, 5, 6), (4, 5, 4, 5)]
    pairs = trace_pairs(MAIN)
    assert pairs[-1] == (2, 3) and len(pairs) == 12


def test_numbers_quoted_in_the_short():
    n = 100_000
    assert (n + 1) * n // 2 == 5_000_050_000                 # pairs
    assert (n - 1).bit_length() == 17                        # halving rounds
    assert 17 * (n + 1) == 1_700_017                         # reads while halving
    assert 3 * n + 2 * n == 500_000                          # reads bound for the two walks
    worst = list(range(1, n + 1)) + [n]                      # the longest way in: both walks take n steps
    first, second = trace_walks(worst)
    assert len(first) == len(second) == n


def test_watch_out_bugs():
    first, _ = trace_walks(MAIN)
    assert first[-1][0] == 6 != find_duplicate(MAIN)         # returning the meeting spot is wrong

    def check_first(nums):
        slow = fast = 0
        while slow != fast:
            slow, fast = nums[slow], nums[nums[fast]]
        slow = 0
        while slow != fast:
            slow, fast = nums[slow], nums[fast]
        return slow

    assert check_first(MAIN) == 0

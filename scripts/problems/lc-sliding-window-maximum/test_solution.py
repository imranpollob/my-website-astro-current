import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (max_window, max_window_brute, max_window_heap,  # noqa: E402
                      max_window_values, trace, trace_heap)

EX, K = [4, 2, 7, 5, 3, 1, 6, 2], 3  # the short's example
RUNGS = [max_window_brute, max_window_heap, max_window]


def test_official_examples():
    for f in RUNGS:
        assert f([1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
        assert f([1], 1) == [1]


def test_our_example():
    for f in RUNGS:
        assert f(EX, K) == [7, 7, 7, 5, 6, 6]


def test_rules_card_and_edges():
    for f in RUNGS:
        assert f([4, 2, 7], 1) == [4, 2, 7]
        assert f([4, 2, 7], 3) == [7]
        assert f([-4, -2, -7], 3) == [-2]
        assert f([5, 5, 5, 5], 2) == [5, 5, 5]
        assert f([9, 7, 4, 1], 2) == [9, 7, 4]
        assert f([1, 4, 7, 9], 2) == [4, 7, 9]
        assert f([-10_000, 10_000], 2) == [10_000]


def test_walk_trace():
    assert trace(EX, K) == [
        (0, None, [], [0], None),
        (1, None, [], [0, 1], None),
        (2, None, [1, 0], [2], 7),       # seven beats two, then four
        (3, None, [], [2, 3], 7),
        (4, None, [], [2, 3, 4], 7),
        (5, 2, [], [3, 4, 5], 5),        # seven ages out
        (6, 3, [5, 4], [6], 6),          # five ages out, six beats one and three
        (7, None, [], [6, 7], 6),
    ]


def test_heap_trace():
    steps = trace_heap(EX, K)
    assert [s[4] for s in steps] == [None, None, 7, 7, 7, 5, 6, 6]
    assert [s[2] for s in steps] == [[], [], [], [], [], [2], [], []]
    # at the end: seven numbers in the heap, only the last three still in the window
    last = steps[-1][3]
    assert len(last) == 7 and sorted(p for p in last if p >= 5) == [5, 6, 7]


def test_reads_card():
    reads = [0] * len(EX)
    for s in range(len(EX) - K + 1):
        for i in range(s, s + K):
            reads[i] += 1
    assert reads == [1, 2, 3, 3, 3, 3, 2, 1] and sum(reads) == 18


def test_cost_numbers():
    n = 100_000
    assert max((n - k + 1) * k for k in range(1, n + 1)) == 50_001 * 50_000 == 2_500_050_000
    assert math.floor(math.log2(n)) + 1 == 17  # levels in a heap of n numbers
    # each position is pushed once and removed at most once
    rng = random.Random(3)
    for _ in range(200):
        nums = [rng.randint(-9, 9) for _ in range(rng.randint(1, 60))]
        k = rng.randint(1, len(nums))
        steps = trace(nums, k)
        gone = [p for s in steps for p in s[2]] + [s[1] for s in steps if s[1] is not None]
        assert len(gone) == len(set(gone)) <= len(nums)


def test_line_always_falls():
    rng = random.Random(5)
    for _ in range(300):
        nums = [rng.randint(-9, 9) for _ in range(rng.randint(1, 30))]
        for _, _, _, line, _ in trace(nums, rng.randint(1, len(nums))):
            assert line == sorted(line)
            assert all(nums[a] >= nums[b] for a, b in zip(line, line[1:]))


def test_side_examples():
    # the falling line card: four beats three, five stops it
    step = trace([7, 5, 3, 4], 4)[-1]
    assert step[1:4] == (None, [2], [0, 1, 3])
    # quiz: six beats three and five, seven stays
    step = trace([7, 5, 3, 6], 4)[-1]
    assert step[1:4] == (None, [2, 1], [0, 3])
    # quiz: a falling list only loses numbers at the front
    assert all(not s[2] for s in trace([9, 7, 4], 2))


def test_watch_out():
    assert max_window([5, 5, 1], 2) == [5, 5]
    assert max_window_values([5, 5, 1], 2) == [5, 1]


def test_random_against_brute():
    rng = random.Random(7)
    for t in range(3000):
        hi = rng.choice([2, 9, 10_000])
        nums = [rng.randint(-hi, hi) for _ in range(rng.randint(1, 40))]
        k = rng.randint(1, len(nums))
        want = [max(nums[s:s + k]) for s in range(len(nums) - k + 1)]
        for f in RUNGS:
            assert f(nums, k) == want
        assert [s[4] for s in trace(nums, k)][k - 1:] == want
        assert [s[4] for s in trace_heap(nums, k)][k - 1:] == want

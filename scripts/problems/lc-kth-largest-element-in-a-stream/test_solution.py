import heapq
import random

import pytest

from solution import (KthLargest, KthLargestNoFill, KthLargestSort, KthLargestSortedK, run,
                      sort_steps, trace)

RUNGS = [KthLargestSort, KthLargestSortedK, KthLargest]


def brute(k, nums, adds):
    """Independent check: the kth largest is the value with fewer than k above it and at least k from it up."""
    seen, out = list(nums), []
    for v in adds:
        seen.append(v)
        out.append(next(x for x in seen if sum(y > x for y in seen) < k <= sum(y >= x for y in seen)))
    return out


# ---------- the two official examples ----------
OFFICIAL = [
    (3, [4, 5, 8, 2], [3, 5, 10, 9, 4], [4, 5, 5, 8, 8]),
    (4, [7, 7, 7, 7, 8, 3], [2, 10, 9, 9], [7, 7, 7, 8]),
]


@pytest.mark.parametrize("k,nums,adds,want", OFFICIAL)
def test_official(k, nums, adds, want):
    assert brute(k, nums, adds) == want
    for cls in RUNGS:
        assert run(cls, k, nums, adds) == want, cls.__name__


# ---------- our example (cover, problem cards, walks) ----------
K, START, ADDS = 3, [40, 70, 20, 90], [60, 30, 80, 80]


def test_our_example():
    want = [60, 60, 70, 80]
    assert brute(K, START, ADDS) == want
    for cls in RUNGS:
        assert run(cls, K, START, ADDS) == want, cls.__name__
    assert sorted(START, reverse=True) == [90, 70, 40, 20]           # third best is 40
    assert sorted(START + [60, 30], reverse=True) == [90, 70, 60, 40, 30, 20]
    assert sorted(START + ADDS, reverse=True) == [90, 80, 80, 70, 60, 40, 30, 20]


def test_sorted_k_walk():
    t = KthLargestSortedK(K, START)
    assert t.best == [40, 70, 90]
    assert t.add(60) == 60 and t.best == [60, 70, 90]
    assert t.add(30) == 60 and t.best == [60, 70, 90]


def test_heap_trace():
    steps = trace(K, START + ADDS)
    # value, heap after the push, dropped, heap after
    assert steps[0] == (40, [40], None, [40])
    assert steps[1] == (70, [40, 70], None, [40, 70])
    assert steps[2] == (20, [20, 70, 40], None, [20, 70, 40])
    assert steps[3] == (90, [20, 70, 40, 90], 20, [40, 70, 90])
    assert steps[4] == (60, [40, 60, 90, 70], 40, [60, 70, 90])
    assert steps[5] == (30, [30, 60, 90, 70], 30, [60, 70, 90])
    assert steps[6] == (80, [60, 70, 90, 80], 60, [70, 80, 90])
    assert steps[7] == (80, [70, 80, 90, 80], 70, [80, 80, 90])


# ---------- edge cases from "The rules" ----------
def test_empty_start():
    for cls in RUNGS:
        assert run(cls, 1, [], [-5, -9, 3]) == [-5, -5, 3], cls.__name__


def test_one_short_of_k():
    for cls in RUNGS:
        assert run(cls, 3, [50, 10], [5, 60]) == [5, 10], cls.__name__


def test_equal_scores_count_one_by_one():
    for cls in RUNGS:
        assert run(cls, 3, [9, 9, 9], [9, 1, 10]) == [9, 9, 9], cls.__name__
        assert run(cls, 2, [8], [8, 7]) == [8, 8], cls.__name__


def test_negatives_and_limits():
    for cls in RUNGS:
        assert run(cls, 2, [-10_000, 10_000], [-10_000, 10_000]) == [-10_000, 10_000], cls.__name__


def test_heap_never_grows_past_k():
    rnd = random.Random(5)
    t = KthLargest(7, [rnd.randint(-99, 99) for _ in range(30)])
    for _ in range(500):
        t.add(rnd.randint(-99, 99))
        assert len(t.heap) == 7


# ---------- the bug on the "Watch out" card ----------
def test_no_fill_bug():
    # starting with k - 1 scores, a small first score is wrongly skipped
    assert run(KthLargestNoFill, 3, [50, 10], [5]) == [10]
    assert brute(3, [50, 10], [5]) == [5]
    assert run(KthLargest, 3, [50, 10], [5]) == [5]
    # and with no scores at all there is no top to read
    with pytest.raises(IndexError):
        run(KthLargestNoFill, 1, [], [5])


# ---------- random: every rung against the brute force ----------
def test_random():
    rnd = random.Random(703)
    for case in range(3000):
        span = rnd.choice([3, 20, 10_000])
        nums = [rnd.randint(-span, span) for _ in range(rnd.randint(0, 12))]
        k = rnd.randint(1, len(nums) + 1)
        adds = [rnd.randint(-span, span) for _ in range(rnd.randint(1, 12))]
        want = brute(k, nums, adds)
        for cls in RUNGS:
            assert run(cls, k, nums, adds) == want, (case, cls.__name__, k, nums, adds)


def test_cost_numbers():
    # the cost cards, at the real limits: 10,000 starting scores and 10,000 adds
    assert 2.0e9 < sort_steps(10_000, 10_000) < 2.2e9
    levels = 14                                                    # ceil(log2(10_001))
    assert 2 ** (levels - 1) < 10_001 <= 2 ** levels
    assert 10_000 * 2 * levels == 280_000

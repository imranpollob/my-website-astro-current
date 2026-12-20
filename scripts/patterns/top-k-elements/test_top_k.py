import heapq
import random
from collections import Counter

from top_k import top_k_largest, k_closest, trace

NUMS, K = [4, 9, 2, 7, 3, 5, 8, 1], 3
POINTS, KP = [(3, 1), (-1, 2), (2, -2), (0, 1), (-3, -3)], 2


def dist(p):
    return p[0] * p[0] + p[1] * p[1]


def test_example():
    assert sorted(top_k_largest(NUMS, K)) == [7, 8, 9]
    assert sorted(k_closest(POINTS, KP)) == [(-1, 2), (0, 1)]


def test_edges():
    assert top_k_largest([], 3) == []
    assert top_k_largest([5, 1], 0) == []
    assert sorted(top_k_largest([5, 1], 5)) == [1, 5]
    assert sorted(top_k_largest([2, 2, 2, 1], 2)) == [2, 2]
    assert sorted(top_k_largest([-3, -1, -7], 2)) == [-3, -1]
    assert k_closest([], 2) == []
    assert k_closest([(1, 1)], 0) == []
    assert sorted(k_closest([(1, 1), (0, 0)], 5)) == [(0, 0), (1, 1)]


def test_random_largest_against_sorting():
    rng = random.Random(1)
    for _ in range(3000):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(0, 15))]
        k = rng.randint(0, 17)
        got = top_k_largest(nums, k)
        exp = sorted(nums, reverse=True)[:k] if k > 0 else []
        assert sorted(got) == sorted(exp)
        assert sorted(got) == sorted(heapq.nlargest(max(k, 0), nums))


def test_random_closest_against_sorting():
    rng = random.Random(2)
    for _ in range(3000):
        pts = [(rng.randint(-6, 6), rng.randint(-6, 6)) for _ in range(rng.randint(0, 12))]
        k = rng.randint(0, 14)
        got = k_closest(pts, k)
        exp = sorted(pts, key=dist)[:k] if k > 0 else []
        assert len(got) == len(exp)
        assert sorted(map(dist, got)) == sorted(map(dist, exp))   # ties may pick other points
        assert not (Counter(got) - Counter(pts))                   # every answer is a real input point


def test_trace_matches_heapq():
    rng = random.Random(3)
    for _ in range(1000):
        nums = [rng.randint(-9, 9) for _ in range(rng.randint(0, 12))]
        k = rng.randint(1, 3)   # the walks use k = 2 and 3; there the textbook sift gives heapq's exact list
        _, snaps = trace(nums, k, key=lambda v: v)
        heap = []
        for num, snap in zip(nums, snaps):
            if len(heap) < k:
                heapq.heappush(heap, num)
            elif num > heap[0]:
                heapq.heapreplace(heap, num)
            assert snap == heap


def test_walk_largest():
    events, snaps = trace(NUMS, K, key=lambda v: v)
    assert events == [
        ("push", 4, []),
        ("push", 9, []),
        ("push", 2, [(2, 0)]),
        ("replace", 7, 2, [(0, 2)]),
        ("skip", 3),
        ("replace", 5, 4, []),
        ("replace", 8, 5, [(0, 2)]),
        ("skip", 1),
    ]
    assert snaps == [[4], [4, 9], [2, 9, 4], [4, 9, 7], [4, 9, 7], [5, 9, 7], [7, 9, 8], [7, 9, 8]]


def test_walk_closest():
    events, snaps = trace(POINTS, KP, key=lambda p: -dist(p))
    assert [dist(p) for p in POINTS] == [10, 5, 8, 1, 18]
    assert events == [
        ("push", (3, 1), []),
        ("push", (-1, 2), []),
        ("replace", (2, -2), (3, 1), []),
        ("replace", (0, 1), (2, -2), [(0, 1)]),
        ("skip", (-3, -3)),
    ]
    assert [[dist(p) for p in s] for s in snaps] == [[10], [10, 5], [8, 5], [5, 1], [5, 1]]

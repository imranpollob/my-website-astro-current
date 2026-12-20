import itertools
import random
from k_way_merge import (merge_k, smallest_range, kth_smallest, scan_merge, push_trace,
                         merge_trace, range_trace)

LISTS = [[2, 6, 9], [1, 7, 8], [3, 4, 10]]
RANGE_LISTS = [[1, 9, 14], [5, 10, 20], [8, 12, 16]]


def brute_range(lists):
    """Try every choice of one number per list; smallest width, then smallest start."""
    best = None
    for pick in itertools.product(*lists):
        lo, hi = min(pick), max(pick)
        if best is None or (hi - lo, lo) < (best[1] - best[0], best[0]):
            best = (lo, hi)
    return best


def test_example_merge():
    assert merge_k(LISTS) == [1, 2, 3, 4, 6, 7, 8, 9, 10]


def test_edges():
    assert merge_k([]) == []
    assert merge_k([[], []]) == []
    assert merge_k([[5]]) == [5]
    assert merge_k([[], [1, 1], [1]]) == [1, 1, 1]
    assert smallest_range([[4]]) == (4, 4)
    assert smallest_range([[1, 2], [1, 2]]) == (1, 1)
    assert kth_smallest([[3], [1, 2]], 1) == 1
    assert kth_smallest([[3], [1, 2]], 3) == 3


def test_random_merge_against_sorted():
    rng = random.Random(1)
    for _ in range(3000):
        lists = [sorted(rng.randint(-20, 20) for _ in range(rng.randint(0, 8))) for _ in range(rng.randint(0, 6))]
        assert merge_k(lists) == sorted(x for lst in lists for x in lst)
        assert scan_merge(lists)[0] == sorted(x for lst in lists for x in lst)


def test_random_range_against_brute():
    rng = random.Random(2)
    for _ in range(3000):
        lists = [sorted(rng.randint(0, 30) for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(1, 4))]
        lo, hi = smallest_range(lists)
        b = brute_range(lists)
        assert hi - lo == b[1] - b[0]
        assert all(any(lo <= x <= hi for x in lst) for lst in lists)
        assert (lo, hi) == b  # same tie rule: the earliest start


def test_random_kth_against_sorted():
    rng = random.Random(3)
    for _ in range(3000):
        lists = [sorted(rng.randint(-20, 20) for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(1, 5))]
        allv = sorted(x for lst in lists for x in lst)
        if not allv:
            continue
        k = rng.randint(1, len(allv))
        assert kth_smallest(lists, k) == allv[k - 1]


def test_scan_cost():
    merged, comps = scan_merge(LISTS)
    assert merged == [1, 2, 3, 4, 6, 7, 8, 9, 10]
    assert comps == 3 * 6 + 3 + 2 + 1  # three fronts while all lists last, then fewer


def test_push_trace():
    states = push_trace(LISTS)
    assert [[v for v, _, _ in s] for s in states] == [[2], [1, 2], [1, 2, 3]]


def test_merge_walk_on_card():
    steps = merge_trace(LISTS)
    assert [(v, i, p) for v, i, p, _, _ in steps] == [
        (1, 1, 7), (2, 0, 6), (3, 2, 4), (4, 2, 10), (6, 0, 9), (7, 1, 8), (8, 1, None), (9, 0, None), (10, 2, None)]
    # the heap as a list (root first), after each pop and after each push
    vals = lambda h: [v for v, _, _ in h]
    assert [vals(a) for _, _, _, a, _ in steps] == [[2, 3], [3, 7], [6, 7], [6, 7], [7, 10], [9, 10], [9, 10], [10], []]
    assert [vals(b) for _, _, _, _, b in steps] == [[2, 3, 7], [3, 7, 6], [4, 7, 6], [6, 7, 10], [7, 10, 9], [8, 10, 9], [9, 10], [10], []]


def test_range_walk_on_card():
    steps = range_trace(RANGE_LISTS)
    assert [(lo, hi, p) for lo, hi, _, p, _ in steps] == [
        (1, 8, 9), (5, 9, 10), (8, 10, 12), (9, 12, 14), (10, 14, 20), (12, 20, 16), (14, 20, None)]
    assert steps[-1][4] == (8, 10) == smallest_range(RANGE_LISTS) == brute_range(RANGE_LISTS)


def test_kth_on_card():
    assert kth_smallest(LISTS, 4) == 4

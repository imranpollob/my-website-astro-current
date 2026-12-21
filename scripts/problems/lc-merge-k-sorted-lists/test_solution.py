import random

import pytest

from solution import (Node, build_all, heap_comparisons, merge_by_sorting, merge_in_pairs, merge_k_lists,
                      merge_one_at_a_time, one_at_a_time_comparisons, pairs_comparisons, to_list, trace_heap,
                      trace_one_at_a_time, trace_pairs)

RUNGS = [merge_one_at_a_time, merge_k_lists, merge_in_pairs]
ALL = [merge_by_sorting] + RUNGS


def run(fn, vals_lists):
    return to_list(fn(build_all(vals_lists)))


# The official LeetCode examples
OFFICIAL = [
    ([[1, 4, 5], [1, 3, 4], [2, 6]], [1, 1, 2, 3, 4, 4, 5, 6]),
    ([], []),
    ([[]], []),
]

# Our own examples and the edge cases from the rules and edge cases cards
OURS = [
    ([[3, 7], [5], [1, 5, 9], [2, 8]], [1, 2, 3, 5, 5, 7, 8, 9]),       # the walk
    ([[2, 7], [1, 4], [3, 6]], [1, 2, 3, 4, 6, 7]),                    # the cover
    ([[], [4, 6], []], [4, 6]),                                         # empty lists mixed in
    ([[], [], []], []),
    ([[5]], [5]),
    ([[4], [4], [4]], [4, 4, 4]),                                       # ties
    ([[-10000, 0, 10000], [-10000]], [-10000, -10000, 0, 10000]),        # value limits
    ([[1], [2], [3], [4], [5]], [1, 2, 3, 4, 5]),
    ([[5], [4], [3], [2], [1]], [1, 2, 3, 4, 5]),
]


@pytest.mark.parametrize("fn", ALL)
@pytest.mark.parametrize("vals,want", OFFICIAL + OURS)
def test_fixed(fn, vals, want):
    assert run(fn, vals) == want


@pytest.mark.parametrize("fn", RUNGS)
def test_reuses_the_nodes(fn):
    lists = build_all([[3, 7], [5], [1, 5, 9], [2, 8]])
    ids = set()
    for head in lists:
        while head:
            ids.add(id(head))
            head = head.next
    out = fn(lists)
    got = []
    while out:
        got.append(id(out))
        out = out.next
    assert sorted(got) == sorted(ids)


def test_tie_needs_the_list_number():
    """Pushing (value, node) crashes on a tie, because nodes cannot be compared. (value, i, node) does not."""
    import heapq
    a, b = Node(5), Node(5)
    heap = []
    heapq.heappush(heap, (5, a))
    with pytest.raises(TypeError):
        heapq.heappush(heap, (5, b))
    assert run(merge_k_lists, [[5], [5]]) == [5, 5]


def test_walk_trace():
    steps = trace_heap([[3, 7], [5], [1, 5, 9], [2, 8]])
    assert [(v, i, p) for v, i, p, _ in steps] == [
        (1, 2, 5), (2, 3, 8), (3, 0, 7), (5, 1, None), (5, 2, 9), (7, 0, None), (8, 3, None), (9, 2, None)]
    # heap never holds more than one front per list
    for *_, heap in steps:
        assert len({j for _, j in heap}) == len(heap) <= 4
    assert steps[3][3] == [(5, 2), (7, 0), (8, 3)]


def test_one_at_a_time_trace():
    tr = trace_one_at_a_time([[3, 7], [5], [1, 5, 9], [2, 8]])
    assert [r for r, _ in tr] == [[3, 7], [3, 5, 7], [1, 3, 5, 5, 7, 9], [1, 2, 3, 5, 5, 7, 8, 9]]
    assert [c for _, c in tr] == [0, 2, 5, 7]


def test_pairs_trace():
    tr = trace_pairs([[3, 7], [5], [1, 5, 9], [2, 8]])
    assert [r for r, _ in tr] == [[[3, 5, 7], [1, 2, 5, 8, 9]], [[1, 2, 3, 5, 5, 7, 8, 9]]]
    assert [c for _, c in tr] == [2 + 4, 6]


def test_one_at_a_time_worst_case_formula():
    # k lists of one node each, in increasing order: merge number m compares m - 1 times.
    for k in (1, 2, 10, 200):
        assert one_at_a_time_comparisons([[v] for v in range(k)]) == k * (k - 1) // 2
    assert 10000 * 9999 // 2 == 49_995_000


def test_cost_numbers_at_the_limit():
    worst = [[v] for v in range(10000)]       # ten thousand lists of one node: the most lists allowed
    h = heap_comparisons(worst)
    p = pairs_comparisons(worst)
    assert h == 131_029, h
    assert p == 71_712, p


def random_lists(rng):
    k = rng.randint(0, 8)
    out = []
    for _ in range(k):
        n = rng.randint(0, 6)
        out.append(sorted(rng.randint(-5, 5) for _ in range(n)))
    return out


def test_random_against_sorting():
    rng = random.Random(23)
    for _ in range(2000):
        vals = random_lists(rng)
        want = sorted(v for lst in vals for v in lst)
        for fn in ALL:
            assert run(fn, vals) == want, (fn.__name__, vals)


def test_random_traces_match():
    rng = random.Random(7)
    for _ in range(500):
        vals = random_lists(rng)
        want = sorted(v for lst in vals for v in lst)
        assert [v for v, *_ in trace_heap(vals)] == want
        if len(vals) > 1:
            assert trace_pairs(vals)[-1][0] == [want]
        if vals:
            assert trace_one_at_a_time(vals)[-1][0] == want

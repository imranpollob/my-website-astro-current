import math
import random

from solution import (Node, build, count_comparisons, merge_by_sorting, merge_recursive,
                      merge_two_lists, to_list, trace_merge)

RUNGS = [merge_by_sorting, merge_two_lists, merge_recursive]


def brute(vals1, vals2):
    # straight from the statement: every value, in non-decreasing order
    return sorted(vals1 + vals2)


def nodes_of(head):
    out = []
    while head:
        out.append(head)
        head = head.next
    return out


def run(rung, vals1, vals2):
    return to_list(rung(build(vals1), build(vals2)))


def check(vals1, vals2):
    want = brute(vals1, vals2)
    for rung in RUNGS:
        assert run(rung, vals1, vals2) == want, (rung.__name__, vals1, vals2)


def test_official_examples():
    check([1, 2, 4], [1, 3, 4])        # [1,1,2,3,4,4]
    check([], [])                      # []
    check([], [0])                     # [0]


def test_our_examples():
    check([2, 6], [1, 5, 6])           # the walk: [1,2,5,6,6]
    check([3, 4], [9])
    check([1, 4, 7], [2, 3, 9])


def test_edge_cases():
    check([], [])
    check([], [5])
    check([5], [])
    check([-100], [100])
    check([100], [-100])
    check([7, 7, 7], [7, 7])           # all ties
    check([-3, -1, 0], [-2])           # negatives
    check([1, 2, 3], [4, 5, 6])        # one list entirely first
    check([4, 5, 6], [1, 2, 3])        # one list entirely second


def test_empty_cases_return_the_other_list():
    for rung in RUNGS:
        assert rung(None, None) is None
        a = build([1, 2])
        assert rung(a, None) is a
        b = build([3])
        assert rung(None, b) is b


def test_reuses_the_original_nodes():
    # the statement: the merged list holds all the original nodes, relinked
    for rung in RUNGS:
        l1, l2 = build([2, 6]), build([1, 5, 6])
        before = nodes_of(l1) + nodes_of(l2)
        out = nodes_of(rung(l1, l2))
        assert len(out) == len(before) == 5
        assert {id(n) for n in out} == {id(n) for n in before}
        assert out[-1].next is None


def test_ties_take_list_one_first():
    # both loop versions take list one on a tie, so the node order is stable
    for rung in (merge_two_lists, merge_recursive, merge_by_sorting):
        l1, l2 = build([5]), build([5])
        a, b = l1, l2
        out = nodes_of(rung(l1, l2))
        assert out == [a, b]


def test_walk_trace():
    # the example on the walk card: list one 2, 6 and list two 1, 5, 6
    picks, rest = trace_merge([2, 6], [1, 5, 6])
    assert picks == [(2, 1, 1, "two"), (2, 5, 2, "one"), (6, 5, 5, "two"), (6, 6, 6, "one")]
    assert rest == ("two", [6])
    assert [p[2] for p in picks] + rest[1] == [1, 2, 5, 6, 6]


def test_other_traces():
    assert trace_merge([], []) == ([], None)
    assert trace_merge([], [4]) == ([], ("two", [4]))
    assert trace_merge([3, 8], [4]) == ([(3, 4, 3, "one"), (8, 4, 4, "two")], ("one", [8]))
    # the cover example
    picks, rest = trace_merge([3, 5, 8], [1, 4, 9])
    assert [p[2] for p in picks] + rest[1] == [1, 3, 4, 5, 8, 9]


def test_comparisons_at_most_n_plus_m_minus_one():
    rng = random.Random(21)
    for _ in range(500):
        a = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 50)))
        b = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 50)))
        n = len(a) + len(b)
        assert count_comparisons(a, b) <= max(0, n - 1)
    # the limit: fifty and fifty, interleaved, takes n - 1 comparisons
    a = list(range(0, 100, 2))
    b = list(range(1, 100, 2))
    assert count_comparisons(a, b) == 99


def test_cost_figures():
    # the cost card: one hundred nodes at most
    assert round(100 * math.log2(100)) == 664


def test_fifty_and_fifty():
    rng = random.Random(3)
    a = sorted(rng.randint(-100, 100) for _ in range(50))
    b = sorted(rng.randint(-100, 100) for _ in range(50))
    check(a, b)


def test_random_against_brute_force():
    rng = random.Random(21)
    for _ in range(1500):
        a = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 50)))
        b = sorted(rng.randint(-100, 100) for _ in range(rng.randint(0, 50)))
        check(a, b)
    for _ in range(300):    # lots of ties
        a = sorted(rng.randint(-2, 2) for _ in range(rng.randint(0, 12)))
        b = sorted(rng.randint(-2, 2) for _ in range(rng.randint(0, 12)))
        check(a, b)

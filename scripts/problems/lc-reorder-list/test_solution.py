import random
import sys

from solution import (Node, round_hops, build, find_middle, reorder_array, reorder_list, reorder_walk, reverse_list,
                      split_halves, to_list, trace_array, trace_flip, trace_middle, trace_walk, trace_weave,
                      walk_hops, walk_hops_formula, weave)

RUNGS = [reorder_walk, reorder_array, reorder_list]


def oracle_order(n):
    """Indices in the order the statement asks for: L0, Ln, L1, Ln-1, ..."""
    out, lo, hi = [], 0, n - 1
    while lo <= hi:
        out.append(lo)
        lo += 1
        if lo <= hi:
            out.append(hi)
            hi -= 1
    return out


def brute(vals):
    return [vals[i] for i in oracle_order(len(vals))]


def make(vals):
    nodes = [Node(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes, (nodes[0] if nodes else None)


def check(vals):
    for rung in RUNGS:
        nodes, head = make(vals)
        assert rung(head) is None, rung.__name__          # in place: nothing returned
        got, cur = [], head
        while cur is not None:
            got.append(cur)
            assert len(got) <= len(vals), ("cycle or extra nodes", rung.__name__, vals)
            cur = cur.next
        want = [nodes[i] for i in oracle_order(len(vals))]
        assert len(got) == len(want) and all(g is w for g, w in zip(got, want)), (rung.__name__, vals, [g.val for g in got])
        assert [n.val for n in nodes] == list(vals), "values must never change"
        assert got[-1].next is None if got else True
        assert [g.val for g in got] == brute(vals)


def test_official_examples():
    check([1, 2, 3, 4])
    check([1, 2, 3, 4, 5])


def test_oracle_matches_the_statement():
    assert brute([1, 2, 3, 4]) == [1, 4, 2, 3]
    assert brute([1, 2, 3, 4, 5]) == [1, 5, 2, 4, 3]


def test_our_examples():
    check([5, 8, 2, 6, 9, 3])
    check([4, 1, 7, 3, 9])


def test_edge_cases():
    check([7])                  # one node
    check([4, 9])               # two nodes
    check([4, 9, 1])            # three nodes
    check([1000, 1, 1000, 1])   # limits and repeats
    check([5, 5, 5, 5, 5])
    check(list(range(1, 51)))


def test_empty_list_is_harmless():
    for rung in RUNGS:
        assert rung(None) is None


def test_example_result():
    for rung in RUNGS:
        head = build([5, 8, 2, 6, 9, 3])
        rung(head)
        assert to_list(head) == [5, 3, 8, 9, 2, 6]
        head = build([4, 1, 7, 3, 9])
        rung(head)
        assert to_list(head) == [4, 9, 1, 3, 7]


def test_random_against_brute():
    rng = random.Random(143)
    for _ in range(1500):
        n = rng.randint(1, 30)
        check([rng.randint(1, 1000) for _ in range(n)])


def test_long_list_without_recursion():
    n = 50000
    nodes, head = make(list(range(n)))
    reorder_list(head)
    got, cur = [], head
    while cur:
        got.append(cur.val)
        cur = cur.next
    assert got == [i for i in oracle_order(n)]


def test_array_rung_long():
    n = 50000
    nodes, head = make(list(range(n)))
    reorder_array(head)
    assert to_list(head) == oracle_order(n)


# ---------- the traces the figures show ----------
def test_trace_walk():
    ev = trace_walk(build([5, 8, 2, 6, 9, 3]))
    assert ev == [(5, 3, [5, 3, 8, 2, 6, 9]), (8, 9, [5, 3, 8, 9, 2, 6])]


def test_hops_formula():
    for n in range(1, 120):
        assert walk_hops(build(list(range(n)))) == walk_hops_formula(n), n
    assert walk_hops_formula(6) == 5 + 3
    big = walk_hops_formula(50000)
    assert abs(big - 50000 ** 2 / 4) / (50000 ** 2 / 4) < 0.01
    assert 600_000_000 < big < 650_000_000


def test_best_way_is_about_one_and_a_half_n():
    n = 50000
    steps, _ = trace_middle(build(list(range(n))))
    slow_moves = len(steps) - 1
    front, back = split_halves(list(range(n)))
    total = slow_moves + len(back) + len(back)          # middle search, flip, weave
    assert abs(total - 1.5 * n) / (1.5 * n) < 0.01
    assert 70000 < total < 80000


def test_round_hops_match_the_figure():
    assert round_hops(build([5, 8, 2, 6, 9, 3])) == [5, 3]
    assert round_hops(build([4, 1, 7, 3, 9])) == [4, 2]
    result = build([5, 8, 2, 6, 9, 3])
    round_hops(result)
    assert to_list(result) == [5, 3, 8, 9, 2, 6]


def test_trace_array():
    ev = trace_array(build([5, 8, 2, 6, 9, 3]))
    assert ev == [(5, 3), (3, 8), (8, 9), (9, 2), (2, 6), (6, None)]


def test_trace_middle_even_and_odd():
    steps, mid = trace_middle(build([5, 8, 2, 6, 9, 3]))
    assert steps == [(5, 8), (8, 6), (2, 3)] and mid == 2
    steps, mid = trace_middle(build([4, 1, 7, 3, 9]))
    assert steps == [(4, 1), (1, 3), (7, None)] and mid == 7


def test_split_halves():
    assert split_halves([5, 8, 2, 6, 9, 3]) == ([5, 8, 2], [3, 9, 6])      # even: equal halves
    assert split_halves([4, 1, 7, 3, 9]) == ([4, 1, 7], [9, 3])            # odd: the front keeps the middle
    assert split_halves([4, 9]) == ([4], [9])
    assert split_halves([7]) == ([7], [])


def test_split_halves_sizes_random():
    rng = random.Random(7)
    for _ in range(500):
        n = rng.randint(1, 40)
        front, back = split_halves(list(range(n)))
        assert len(front) == (n + 1) // 2 and len(back) == n // 2
        assert back == list(range(n))[len(front):][::-1]


def test_trace_flip():
    assert trace_flip(build([6, 9, 3])) == [(6, None), (9, 6), (3, 9)]


def test_trace_weave():
    a, b = build([5, 8, 2]), build([3, 9, 6])
    assert trace_weave(a, b) == [(5, 3, 8, 9), (8, 9, 2, 6), (2, 6, None, None)]
    a, b = build([5, 8, 2]), build([3, 9, 6])
    weave(a, b)
    assert to_list(a) == [5, 3, 8, 9, 2, 6]


def test_odd_weave_trace():
    a, b = build([4, 1, 7]), build([9, 3])
    assert trace_weave(a, b) == [(4, 9, 1, 3), (1, 3, 7, None)]


def test_forgetting_the_cut_makes_a_loop():
    head = build([5, 8, 2, 6, 9, 3])
    middle = find_middle(head)
    second = reverse_list(middle.next)       # the bug: no middle.next = None
    weave(head, second)
    seen, cur = [], head
    while cur and len(seen) < 20:
        seen.append(cur.val)
        cur = cur.next
    assert len(seen) == 20                    # never ends
    assert seen[:7] == [5, 3, 8, 9, 2, 6, 6]  # six points at itself


def test_reverse_helper():
    assert to_list(reverse_list(build([1, 2, 3]))) == [3, 2, 1]
    assert reverse_list(None) is None


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-q"]))

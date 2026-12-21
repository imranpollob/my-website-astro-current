import random
import sys

from solution import (Node, build, reverse_copy, reverse_list, reverse_recursive,
                      to_list, trace_calls, trace_loop)

RUNGS = [reverse_copy, reverse_list, reverse_recursive]


def brute(vals):
    # straight from the statement: the same values, last one first
    return list(reversed(vals))


def run(rung, vals):
    head = build(vals)
    return to_list(rung(head))


def check(vals):
    want = brute(vals)
    for rung in RUNGS:
        assert run(rung, vals) == want, (rung.__name__, vals)


def test_official_examples():
    check([1, 2, 3, 4, 5])
    check([1, 2])
    check([])


def test_our_examples():
    check([6, 2, 8, 4])      # the walks
    check([5, 9])            # two nodes
    check([7])               # one node


def test_edge_cases():
    check([])
    check([0])
    check([-5000])
    check([5000, -5000])
    check([3, 3, 3, 3])      # duplicates
    check([-1, 0, 1])        # negatives
    check([1, 2, 1, 2, 1])   # palindrome list


def test_empty_returns_none():
    for rung in RUNGS:
        assert rung(None) is None


def test_one_node_returns_itself():
    for rung in RUNGS:
        a = Node(9)
        assert rung(a) is a
        assert a.next is None


def test_arrow_rungs_keep_the_same_nodes():
    for rung in (reverse_list, reverse_recursive):
        head = build([6, 2, 8, 4])
        nodes = []
        n = head
        while n:
            nodes.append(n)
            n = n.next
        new_head = rung(head)
        out = []
        n = new_head
        while n:
            out.append(n)
            n = n.next
        assert out == nodes[::-1]          # the very same node objects, reversed
        assert [n.val for n in out] == [4, 8, 2, 6]
        assert nodes[0].next is None       # the old head is the new tail
        assert new_head is nodes[3]


def test_copy_keeps_the_nodes_in_place_and_moves_values():
    head = build([6, 2, 8, 4])
    nodes = []
    n = head
    while n:
        nodes.append(n)
        n = n.next
    assert reverse_copy(head) is head
    assert [n.val for n in nodes] == [4, 8, 2, 6]


def test_loop_trace_on_the_walk():
    # four steps: each shows curr's value and the node its arrow now points at
    assert trace_loop(build([6, 2, 8, 4])) == [(6, None), (2, 6), (8, 2), (4, 8)]
    assert trace_loop(build([5, 9])) == [(5, None), (9, 5)]
    assert trace_loop(build([7])) == [(7, None)]
    assert trace_loop(None) == []


def test_call_trace_on_the_walk():
    # down through the calls, then back up fixing one arrow per call
    assert trace_calls(build([6, 2, 8, 4])) == [
        ("call", 6), ("call", 2), ("call", 8), ("call", 4), ("base", 4),
        ("fix", 8), ("fix", 2), ("fix", 6)]
    assert trace_calls(build([7])) == [("call", 7), ("base", 7)]
    assert trace_calls(None) == []


def test_recursion_depth_is_one_call_per_node():
    # the number of calls open at once equals the number of nodes
    depth = {"now": 0, "max": 0}

    def tracked(head):
        depth["now"] += 1
        depth["max"] = max(depth["max"], depth["now"])
        try:
            if not head or not head.next:
                return head
            new_head = tracked(head.next)
            head.next.next = head
            head.next = None
            return new_head
        finally:
            depth["now"] -= 1

    for n in (1, 2, 10, 50):
        depth["now"] = depth["max"] = 0
        out = to_list(tracked(build(list(range(n)))))
        assert out == list(range(n))[::-1]
        assert depth["max"] == n


def test_five_thousand_nodes():
    vals = list(range(-2500, 2500))
    assert len(vals) == 5000
    assert run(reverse_copy, vals) == brute(vals)
    assert run(reverse_list, vals) == brute(vals)
    # the default limit stops the recursive rung; with a higher limit it passes
    old = sys.getrecursionlimit()
    try:
        sys.setrecursionlimit(1000)
        try:
            run(reverse_recursive, vals)
            raised = False
        except RecursionError:
            raised = True
        assert raised
        sys.setrecursionlimit(20000)
        assert run(reverse_recursive, vals) == brute(vals)
    finally:
        sys.setrecursionlimit(old)


def test_random_against_brute_force():
    rng = random.Random(206)
    for _ in range(1500):
        n = rng.randint(0, 40)
        vals = [rng.randint(-5000, 5000) for _ in range(n)]
        check(vals)
    for _ in range(100):
        vals = [rng.randint(-3, 3) for _ in range(rng.randint(0, 12))]
        check(vals)


def test_reversing_twice_gives_the_original():
    rng = random.Random(7)
    for _ in range(200):
        vals = [rng.randint(-9, 9) for _ in range(rng.randint(0, 30))]
        head = build(vals)
        assert to_list(reverse_list(reverse_list(head))) == vals

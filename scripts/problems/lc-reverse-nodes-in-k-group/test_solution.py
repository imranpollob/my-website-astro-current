import random
import sys

import pytest

import solution as S
from solution import (Node, build, calls_open, pile_size, reverse_k_group, reverse_recursive, reverse_with_stack,
                      reverse_without_count, step_ahead, to_list, trace_flip, trace_loop, trace_recursive, trace_stack)

RUNGS = [reverse_with_stack, reverse_recursive, reverse_k_group]
VALS = [4, 7, 1, 8, 5, 3, 9, 6]


def brute(items, k):
    """The statement on a plain Python list: full blocks reversed, a short last block untouched."""
    out = []
    for i in range(0, len(items), k):
        block = items[i:i + k]
        out += block[::-1] if len(block) == k else block
    return out


def check(vals, k):
    for rung in RUNGS:
        nodes = [Node(v) for v in vals]
        for a, b in zip(nodes, nodes[1:]):
            a.next = b
        want = brute(nodes, k)
        got, cur = [], rung(nodes[0], k)
        while cur is not None:
            got.append(cur)
            assert len(got) <= len(vals), ("cycle or extra nodes", rung.__name__, vals, k)
            cur = cur.next
        assert len(got) == len(want) and all(g is w for g, w in zip(got, want)), (rung.__name__, vals, k)
        assert [n.val for n in nodes] == list(vals), "values must never change"


def test_official_examples():
    assert brute([1, 2, 3, 4, 5], 2) == [2, 1, 4, 3, 5]
    assert brute([1, 2, 3, 4, 5], 3) == [3, 2, 1, 4, 5]
    check([1, 2, 3, 4, 5], 2)
    check([1, 2, 3, 4, 5], 3)


def test_our_examples():
    assert brute(VALS, 3) == [1, 7, 4, 3, 5, 8, 9, 6]
    assert brute(VALS, 1) == VALS
    assert brute(VALS, 2) == [7, 4, 8, 1, 3, 5, 6, 9]
    assert brute(VALS, 8) == VALS[::-1]
    for k in range(1, 9):
        check(VALS, k)


def test_edges():
    check([5], 1)
    check([2, 9], 1)
    check([2, 9], 2)
    check([1] * 7, 3)
    check([0, 1000, 0], 2)


def test_ten_nodes_k_four_leaves_two():
    v = list(range(10))
    assert brute(v, 4)[-2:] == [8, 9]
    check(v, 4)


def test_random_against_brute():
    rng = random.Random(25)
    for _ in range(3000):
        n = rng.randint(1, 24)
        check([rng.randint(0, 1000) for _ in range(n)], rng.randint(1, n))


def test_walk_trace():
    rounds, before, left = trace_loop(VALS, 3)
    assert rounds == [
        {"before": "dummy", "first": 4, "last": 1, "after": 8, "flips": [(4, 8), (7, 4), (1, 7)], "list": [1, 7, 4, 8, 5, 3, 9, 6]},
        {"before": 4, "first": 8, "last": 3, "after": 9, "flips": [(8, 9), (5, 8), (3, 5)], "list": [1, 7, 4, 3, 5, 8, 9, 6]},
    ]
    assert before == 8 and left == [9, 6]


def test_pile_trace():
    assert trace_stack(VALS, 3) == [
        ("push", 4, 1), ("push", 7, 2), ("push", 1, 3), ("pop", 1, 2), ("pop", 7, 1), ("pop", 4, 0),
        ("push", 8, 1), ("push", 5, 2), ("push", 3, 3), ("pop", 3, 2), ("pop", 5, 1), ("pop", 8, 0),
        ("push", 9, 1), ("push", 6, 2), ("keep", 9), ("keep", 6)]
    for n in range(1, 12):
        for k in range(1, n + 1):
            v = list(range(n))
            ev = trace_stack(v, k)
            assert [e[1] for e in ev if e[0] != "push"] == to_list(reverse_with_stack(build(v), k))
            assert max(e[2] for e in ev if e[0] == "push") == pile_size(n, k)


def test_flip_trace():
    assert trace_flip(VALS, 3) == ([(8, 4, (4, 8)), (4, 7, (7, 4)), (7, 1, (1, 7))], (1, 8))


def test_recursion_trace():
    ev, out = trace_recursive(VALS, 3)
    assert ev == [("call", 4), ("call", 8), ("call", 9), ("return", 9), ("return", 3), ("return", 1)]
    assert out == brute(VALS, 3)


def test_the_bug_flips_the_leftovers():
    assert to_list(reverse_without_count(build(VALS), 3)) == [1, 7, 4, 3, 5, 8, 6, 9]


def test_open_calls_and_python_limit(monkeypatch):
    real, depth, most = S.reverse_recursive, 0, 0

    def counted(head, k):
        nonlocal depth, most
        depth += 1
        most = max(most, depth)
        try:
            return real(head, k)
        finally:
            depth -= 1

    monkeypatch.setattr(S, "reverse_recursive", counted)
    for n, k in [(8, 3), (300, 2), (300, 7), (300, 300)]:
        most = 0
        counted(build(range(n)), k)
        assert most == calls_open(n, k)
    monkeypatch.undo()
    assert calls_open(5000, 2) == 2501
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    try:
        with pytest.raises(RecursionError):
            reverse_recursive(build(range(5000)), 2)
        reverse_recursive(build(range(5000)), 50)
    finally:
        sys.setrecursionlimit(old)


def test_pile_size_and_big_inputs():
    assert pile_size(5000, 5000) == 5000 and pile_size(5000, 3) == 3
    v = list(range(5000))
    for k in (1, 2, 3, 4999, 5000):
        for rung in (reverse_with_stack, reverse_k_group):
            assert to_list(rung(build(v), k)) == brute(v, k)


def test_each_node_is_counted_once_and_flipped_once():
    """The loop follows about 2n arrows: k hops to count each group, k to flip it."""
    n, k, hops = 5000, 2, 0
    before = dummy = Node(0, build(range(n)))
    while True:
        cur, left = before, k
        while cur and left:
            cur, left, hops = cur.next, left - 1, hops + 1
        if cur is None:
            break
        first, after = before.next, cur.next
        hops += k
        S.flip(first, after)
        before.next, before = cur, first
    assert 2 * n <= hops <= 2 * n + k and to_list(dummy.next) == brute(list(range(n)), k)


def test_default_recursion_limit_is_1000():
    import subprocess
    out = subprocess.run([sys.executable, "-I", "-c", "import sys; print(sys.getrecursionlimit())"], capture_output=True, text=True)
    assert out.stdout.strip() == "1000"

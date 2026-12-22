import random
import sys
from math import inf

import pytest

from solution import (Node, build, good_nodes, good_parent_only, good_paths, good_stack, good_zero_start,
                      lookups, trace_nodes, trace_paths, trace_stack)

RUNGS = [good_paths, good_nodes, good_stack]

# our example: the cover, the walks
TREE = [5, 3, 8, 6, 4, 7, 8, 5]


def oracle(root):
    """Straight from the statement: for every node, list the whole way from the root to it,
    and count it when none of those numbers is bigger. Iterative, so it works on any depth."""
    count, stack = 0, [(root, [])] if root else []
    while stack:
        node, above = stack.pop()
        if not any(v > node.val for v in above):
            count += 1
        for child in (node.left, node.right):
            if child:
                stack.append((child, above + [node.val]))
    return count


def check(spec, want=None):
    t = build(spec)
    truth = oracle(t)
    if want is not None:
        assert truth == want, spec
    for rung in RUNGS:
        assert rung(t) == truth, (rung.__name__, spec)
    return truth


# ---------- the official examples ----------
def test_official_examples():
    check([3, 1, 4, 3, None, 1, 5], 4)
    check([3, 3, None, 4, 2], 3)
    check([1], 1)


# ---------- our examples ----------
def test_our_example():
    check(TREE, 4)
    good = sorted(path for path, _, _, ok in trace_paths(build(TREE)) if ok)
    assert good == ["", "LL", "R", "RR"]


# ---------- the edge cases from the rules ----------
def test_single_node():
    for v in (-10_000, -1, 0, 1, 10_000):
        check([v], 1)


def test_a_tie_is_good():
    check([5, 5], 2)
    check([5, None, 5], 2)
    check([5, 5, 5, 5, 5, 5, 5], 7)


def test_negative_numbers():
    check([-4], 1)
    check([-4, -2, -9], 2)
    check([-1, -2, -3], 1)
    check([-9, -7, -8, -5], 4)


def test_the_value_limits():
    check([-10_000, 10_000, -10_000], 3)
    check([10_000, -10_000, 10_000], 2)


def test_empty_tree_counts_nothing():
    for rung in RUNGS + [good_parent_only, good_zero_start]:
        assert rung(None) == 0


# ---------- the shortcut and the bug are wrong, on purpose ----------
def test_parent_only_is_wrong_on_our_tree():
    t = build(TREE)
    assert good_parent_only(t) == 5 and oracle(t) == 4       # it wrongly counts the four under the three
    assert good_parent_only(build([5, 3, None, 4])) == 2 and oracle(build([5, 3, None, 4])) == 1


def test_zero_start_is_wrong_on_negative_numbers():
    assert good_zero_start(build([-4])) == 0 and good_nodes(build([-4])) == 1
    assert good_zero_start(build([-4, -2, -9])) == 0 and good_nodes(build([-4, -2, -9])) == 2
    assert good_zero_start(build(TREE)) == 4          # with positive numbers it hides


# ---------- random trees against the oracle ----------
def random_tree(rng, n, lo, hi):
    root = Node(rng.randint(lo, hi))
    free = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = free.pop(rng.randrange(len(free)))
        child = Node(rng.randint(lo, hi))
        setattr(parent, side, child)
        free += [(child, "left"), (child, "right")]
    return root


def test_random_trees_against_the_oracle():
    rng = random.Random(1448)
    fooled = negative = 0
    for i in range(4000):
        lo, hi = [(0, 6), (-6, 6), (-10_000, 10_000), (-9, -1)][i % 4]
        t = random_tree(rng, rng.randint(1, 25), lo, hi)
        truth = oracle(t)
        for rung in RUNGS:
            assert rung(t) == truth, rung.__name__
        count, ev = trace_nodes(t)
        assert count == truth == trace_stack(t)[0] == sum(e[4] for e in ev if e[0] == "call")
        assert lookups(t) == sum(len(a) for _, _, a, _ in trace_paths(t))
        fooled += good_parent_only(t) != truth
        negative += good_zero_start(t) != truth
    assert fooled >= 1000 and negative >= 1000, (fooled, negative)


def test_big_random_trees():
    rng = random.Random(7)
    for _ in range(30):
        t = random_tree(rng, rng.randint(300, 900), -50, 50)
        for rung in RUNGS:
            assert rung(t) == oracle(t)


# ---------- the exact traces the figures show ----------
def test_parent_only_marks_on_our_tree():
    marked = []

    def go(n, parent, path):
        if n is None:
            return
        if n.val >= parent:
            marked.append(path)
        go(n.left, n.val, path + "L")
        go(n.right, n.val, path + "R")

    go(build(TREE), -inf, "")
    assert sorted(marked) == ["", "LL", "LR", "R", "RR"] and len(marked) == good_parent_only(build(TREE))


def test_paths_trace_on_our_tree():
    ev = trace_paths(build(TREE))
    assert [(p, v, a, ok) for p, v, a, ok in ev] == [
        ("", 5, (), True), ("L", 3, (5,), False), ("LL", 6, (5, 3), True), ("LLL", 5, (5, 3, 6), False),
        ("LR", 4, (5, 3), False), ("R", 8, (5,), True), ("RL", 7, (5, 8), False), ("RR", 8, (5, 8), True)]
    assert lookups(build(TREE)) == 13


def test_walk_trace_on_our_tree():
    count, ev = trace_nodes(build(TREE))
    assert count == 4
    calls = [(e[1], e[2], e[3], e[4]) for e in ev if e[0] == "call"]
    assert calls == [("", 5, -inf, True), ("L", 3, 5, False), ("LL", 6, 5, True), ("LLL", 5, 6, False),
                     ("LR", 4, 5, False), ("R", 8, 5, True), ("RL", 7, 8, False), ("RR", 8, 8, True)]
    back = [(e[1], e[3]) for e in ev if e[0] == "return"]
    assert back == [("LLL", 0), ("LL", 1), ("LR", 0), ("L", 1), ("RL", 0), ("RR", 1), ("R", 2), ("", 4)]


def test_stack_trace_on_our_tree():
    count, ev = trace_stack(build(TREE))
    assert count == 4
    assert [e[2] for e in ev] == [5, 3, 6, 5, 4, 8, 7, 8]
    assert [[(v, b) for _, v, b in e[5]] for e in ev][:4] == [
        [(8, 5), (3, 5)],
        [(8, 5), (4, 5), (6, 5)],
        [(8, 5), (4, 5), (5, 6)],
        [(8, 5), (4, 5)],
    ]


# ---------- the cost card: a long line of nodes ----------
def chain(n, side="left"):
    """A long line of n nodes whose numbers rise going down, so every node is good."""
    nodes = [Node(i - n // 2) for i in range(n)]
    for i in range(n - 1):
        setattr(nodes[i], side, nodes[i + 1])
    return nodes[0]


def test_lookups_on_a_long_line():
    for n in (1, 2, 5, 50, 400):
        assert lookups(chain(n)) == n * (n - 1) // 2
    # the number on the cost card, counted by walking the real line of a hundred thousand nodes
    assert lookups(chain(100_000)) == 4_999_950_000


# ---------- very deep trees (the cost card and the own stack card) ----------
def test_long_line_needs_your_own_stack():
    assert sys.getrecursionlimit() < 5000
    for side in ("left", "right"):
        assert good_stack(chain(100_000, side)) == 100_000
    with pytest.raises(RecursionError):
        good_nodes(chain(5000))
    with pytest.raises(RecursionError):
        good_paths(chain(5000))


def test_recursive_rung_works_when_the_limit_is_raised():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        assert good_nodes(chain(10_000)) == 10_000
    finally:
        sys.setrecursionlimit(old)


def test_shortest_tree_of_a_hundred_thousand_nodes_is_seventeen_levels():
    n = 100_000

    def make(lo, hi):
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        return Node(mid, make(lo, mid - 1), make(mid + 1, hi))

    t = make(0, n - 1)

    def height(x):
        return 0 if x is None else 1 + max(height(x.left), height(x.right))

    assert height(t) == 17 and good_nodes(t) == good_stack(t)

import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (BEFORE, Node, balanced_bug, balanced_top_down, build, chain, check, check_trace,  # noqa: E402
                      example, full, height, is_balanced, one_pass_visits, top_down_trace, top_down_visits,
                      watch_out_tree)

RUNGS = [balanced_top_down, is_balanced]


def rand_tree(rng, n, lean):
    """A random binary tree with n nodes. lean 0 splits the nodes evenly (mostly balanced);
    higher values let the two sides differ more."""
    if n == 0:
        return None
    half = (n - 1) // 2
    left = max(0, min(n - 1, half + rng.randint(-lean, lean)))
    if rng.random() < 0.5:
        left = n - 1 - left
    return Node(rng.randint(-10_000, 10_000), rand_tree(rng, left, lean), rand_tree(rng, n - 1 - left, lean))


def all_nodes(root):
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        yield node
        stack += [k for k in (node.left, node.right) if k]


def levels(root):
    n, level = 0, [root] if root else []
    while level:
        n += 1
        level = [k for node in level for k in (node.left, node.right) if k]
    return n


def brute(root):
    """The definition, independent of every rung: every node, heights counted level by level."""
    return all(abs(levels(n.left) - levels(n.right)) <= 1 for n in all_nodes(root))


# ---------- the official examples ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_official_examples(fn):
    assert fn(build([3, 9, 20, None, None, 15, 7])) is True
    assert fn(build([1, 2, 2, 3, 3, None, None, 4, 4])) is False
    assert fn(build([])) is True


# ---------- edge cases from the rules ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_edges(fn):
    assert fn(None) is True
    assert fn(Node(-10_000)) is True
    assert fn(build([1, 2])) is True                 # a gap of exactly one is allowed
    assert fn(chain(2)) is True
    assert fn(chain(3)) is False                     # a gap of two is not
    # the root's two sides have the same height, but a deeper node is off
    assert fn(build([1, 2, 3, 4, None, None, 5, 6, None, None, 7])) is False
    # very different node counts, but every height gap is at most one
    lop = Node(0, full(7), full(4))
    assert (sum(1 for _ in all_nodes(lop.left)), sum(1 for _ in all_nodes(lop.right))) == (7, 4)
    assert fn(lop) is True
    assert fn(build([5, -5, 5, -5])) is True         # values never matter


# ---------- the examples the short walks through ----------
def test_the_two_problem_cards():
    before = build(BEFORE)
    assert is_balanced(before) and balanced_top_down(before)
    heights = {n.val: (height(n.left), height(n.right)) for n in all_nodes(before)}
    assert heights == {30: (2, 2), 17: (1, 0), 42: (1, 1), 8: (0, 0), 36: (0, 0), 50: (0, 0)}
    after = example()
    assert not is_balanced(after) and not balanced_top_down(after)
    heights = {n.val: (height(n.left), height(n.right)) for n in all_nodes(after)}
    assert heights[30] == (3, 2)                     # the top node looks fine
    assert heights[17] == (2, 0) and heights[8] == (1, 1)
    assert [v for v, (a, b) in heights.items() if abs(a - b) > 1] == [17]


def test_example_top_down():
    assert top_down_trace(example()) == [(30, 3, 2, True), (17, 2, 0, False)]
    assert top_down_visits(example()) == 10          # 7 under 30, then 8, 3 and 11 again


def test_example_walk():
    assert check_trace(example()) == [
        ("call", 30), ("call", 17), ("call", 8), ("call", 3),
        ("empty", 3, "left"), ("empty", 3, "right"), ("return", 3, 0, 0, 1),
        ("call", 11), ("empty", 11, "left"), ("empty", 11, "right"), ("return", 11, 0, 0, 1),
        ("return", 8, 1, 1, 2),
        ("empty", 17, "right"), ("return", 17, 2, 0, -1),
        ("return", 30, -1, None, -1),
    ]
    assert check(example()) == -1
    assert one_pass_visits(example()) == 5           # 30, 17, 8, 3, 11: the right side is skipped


def test_trace_matches_the_code():
    rng = random.Random(7)
    for _ in range(500):
        t = rand_tree(rng, rng.randint(0, 30), rng.choice([0, 1, 2]))
        ev = check_trace(t)
        assert (ev[-1][4] if ev else 0) == check(t)
        assert sum(e[0] == "call" for e in ev) == one_pass_visits(t)


def test_watch_out_bug():
    t = watch_out_tree()
    assert is_balanced(t) is False and balanced_top_down(t) is False and brute(t) is False
    assert check(t.left) == -1 and t.right is None
    assert balanced_bug(t) is True                   # -1 against 0 looks like a gap of one


# ---------- every rung against the definition ----------
def test_random_trees():
    rng = random.Random(2026)
    seen = {True: 0, False: 0}
    for _ in range(4000):
        t = rand_tree(rng, rng.randint(0, 40), rng.choice([0, 0, 1, 2, 5, 20]))
        want = brute(t)
        seen[want] += 1
        for fn in RUNGS:
            assert fn(t) is want, fn.__name__
    assert seen[True] > 1000 and seen[False] > 1000, seen


def test_random_from_level_lists():
    rng = random.Random(11)
    for _ in range(1500):
        lst = [rng.choice([None, 1, 2, 3, 4]) for _ in range(rng.randint(0, 20))]
        if lst:
            lst[0] = 0
        t = build(lst)
        assert all(fn(t) is brute(t) for fn in RUNGS)


# ---------- the cost cards ----------
def test_small_full_tree_counts():
    assert top_down_visits(full(15)) == 34 and one_pass_visits(full(15)) == 15


def test_five_thousand_node_counts():
    t = full(5000)
    assert is_balanced(t) and levels(t) == 13
    assert top_down_visits(t) == 51_822
    assert one_pass_visits(t) == 5000


def test_long_line_is_caught_at_the_top():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        line = chain(5000)
        assert top_down_visits(line) == 4999         # one measurement, then stop
        assert one_pass_visits(line) == 5000
        assert not is_balanced(line)
    finally:
        sys.setrecursionlimit(old)


def test_long_line_passes_the_default_recursion_limit():
    assert sys.getrecursionlimit() < 5000
    with pytest.raises(RecursionError):
        is_balanced(chain(5000))
    with pytest.raises(RecursionError):
        balanced_top_down(chain(5000))

import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (Node, all_paths, build, chain, comb, depth_all_paths, depth_bug_empty_is_one,  # noqa: E402
                      depth_levels, depth_stack, depth_trace, example, levels_trace, max_depth, path_copies,
                      paths_in_order, size)

RUNGS = [depth_all_paths, max_depth, depth_levels, depth_stack]
ITERATIVE = [depth_levels, depth_stack]


def rand_tree(rng, n):
    """A random binary tree with n nodes and random values, of random shape."""
    if n == 0:
        return None
    left_n = rng.randint(0, n - 1)
    if rng.random() < 0.3:
        left_n = rng.choice([0, n - 1])
    return Node(rng.randint(-100, 100), rand_tree(rng, left_n), rand_tree(rng, n - 1 - left_n))


def brute(root):
    """The definition, kept separate from every rung: the longest root to leaf path, in nodes."""
    if root is None:
        return 0
    if root.left is None and root.right is None:
        return 1
    return 1 + max(brute(k) for k in (root.left, root.right) if k)


# ---------- the official examples ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_official_examples(fn):
    assert fn(build([3, 9, 20, None, None, 15, 7])) == 3
    assert fn(build([1, None, 2])) == 2


# ---------- edge cases from the rules ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_edges(fn):
    assert fn(None) == 0
    assert fn(build([])) == 0
    assert fn(Node(-100)) == 1
    assert fn(chain(5, "left")) == 5
    assert fn(chain(5, "right")) == 5
    assert fn(build([1, 2, 3])) == 2
    assert fn(build([0, -100, 100, None, -5])) == 3  # values never matter


def test_builder():
    t = example()
    assert (t.val, t.left.val, t.right.val) == (8, 5, 12)
    assert (t.left.left.val, t.left.right.val, t.right.left, t.right.right.val) == (2, 6, None, 9)
    assert t.left.right.left.val == 4 and t.left.right.right is None
    assert size(t) == 7


# ---------- the example the short walks through ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_example(fn):
    assert fn(example()) == 4


def test_example_paths():
    assert paths_in_order(example()) == [[8, 5, 2], [8, 5, 6, 4], [8, 12, 9]]


def test_example_trace():
    assert depth_trace(example()) == [
        ("call", 8), ("call", 5), ("call", 2),
        ("empty", 2, "left"), ("empty", 2, "right"), ("return", 2, 0, 0, 1),
        ("call", 6), ("call", 4),
        ("empty", 4, "left"), ("empty", 4, "right"), ("return", 4, 0, 0, 1),
        ("empty", 6, "right"), ("return", 6, 1, 0, 2),
        ("return", 5, 1, 2, 3),
        ("call", 12), ("empty", 12, "left"), ("call", 9),
        ("empty", 9, "left"), ("empty", 9, "right"), ("return", 9, 0, 0, 1),
        ("return", 12, 0, 1, 2),
        ("return", 8, 3, 2, 4),
    ]


def test_example_levels():
    assert levels_trace(example()) == [[8], [5, 12], [2, 6, 9], [4]]


def test_trace_matches_the_code():
    rng = random.Random(7)
    for _ in range(200):
        t = rand_tree(rng, rng.randint(0, 25))
        ev = depth_trace(t)
        assert (ev[-1][4] if ev else 0) == max_depth(t)
        assert len([e for e in ev if e[0] == "call"]) == size(t)
        # a binary tree with n nodes has n + 1 empty spots
        assert len([e for e in ev if e[0] == "empty"]) == (size(t) + 1 if t else 0)


# ---------- every rung against the definition ----------
def test_random_trees():
    rng = random.Random(2026)
    for _ in range(1500):
        t = rand_tree(rng, rng.randint(0, 40))
        want = brute(t)
        for fn in RUNGS:
            assert fn(t) == want, (fn.__name__, want)


def test_random_from_level_lists():
    rng = random.Random(11)
    for _ in range(1000):
        n = rng.randint(0, 30)
        lst = [rng.choice([None, rng.randint(-100, 100)]) for _ in range(n)]
        if lst:
            lst[0] = rng.randint(-100, 100)
        t = build(lst)
        want = brute(t)
        assert all(fn(t) == want for fn in RUNGS)


# ---------- the cost card ----------
def test_all_paths_copies_match_the_counter():
    rng = random.Random(3)
    for _ in range(300):
        t = rand_tree(rng, rng.randint(0, 30))
        found = paths_in_order(t)
        assert sum(len(p) for p in found) == path_copies(t)


def test_comb_cost_numbers():
    for spine in (1, 2, 10, 200):
        t = comb(spine)
        assert size(t) == 2 * spine
        assert path_copies(t) == (spine + 1) * (spine + 2) // 2 - 1
        assert depth_levels(t) == depth_stack(t) == spine + 1
    t = comb(300)
    found = paths_in_order(t)
    assert sum(len(p) for p in found) == path_copies(t) == 45_450
    assert path_copies(comb(5000)) == 12_507_500 and size(comb(5000)) == 10_000


def test_the_top_node_is_written_in_every_path():
    found = paths_in_order(example())
    assert [sum(v in p for p in found) for v in (8, 5, 12, 2, 6, 4, 9)] == [3, 2, 1, 1, 1, 1, 1]


def test_balanced_ten_thousand_is_fourteen_levels():
    # a complete tree of 10,000 nodes: the shortest possible tree, 14 levels (2**13 < 10,000 <= 2**14 - 1)
    t = build(list(range(1, 10_001)))
    assert size(t) == 10_000 and depth_levels(t) == 14 == max_depth(t)


# ---------- very deep trees ----------
def test_long_line_needs_no_recursion():
    for side in ("left", "right"):
        line = chain(10_000, side)
        assert all(fn(line) == 10_000 for fn in ITERATIVE)
    assert depth_levels(comb(5000)) == depth_stack(comb(5000)) == 5001


def test_long_line_overflows_the_recursive_rungs():
    assert sys.getrecursionlimit() < 5000
    with pytest.raises(RecursionError):
        max_depth(chain(5000))
    with pytest.raises(RecursionError):
        depth_all_paths(chain(5000))


def test_recursive_rungs_work_when_the_limit_is_raised():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        assert max_depth(chain(10_000)) == 10_000
        t = comb(300)
        assert depth_all_paths(t) == 301
    finally:
        sys.setrecursionlimit(old)


# ---------- the watch out card ----------
def test_empty_is_one_bug():
    assert depth_bug_empty_is_one(None) == 1 and max_depth(None) == 0
    assert depth_bug_empty_is_one(Node(5)) == 2 and max_depth(Node(5)) == 1
    assert depth_bug_empty_is_one(example()) == 5
    rng = random.Random(5)
    for _ in range(300):
        t = rand_tree(rng, rng.randint(0, 30))
        assert depth_bug_empty_is_one(t) == max_depth(t) + 1

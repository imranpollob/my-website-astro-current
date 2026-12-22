import random
import sys

import pytest

sys.dont_write_bytecode = True
from solution import (Node, bfs_trace, chain, complete_tree, deepest_calls, depth_first_trace,  # noqa: E402
                      example_tree, most_waiting,
                      from_list, last_at_depth, live_size_trace, rewalk_trace, rewalk_visits,
                      right_children_only_bug, right_view, right_view_depth_first,
                      right_view_live_size_bug, right_view_rewalk)

RUNGS = [right_view_rewalk, right_view, right_view_depth_first]


def snapshot(root):
    """The tree as nested tuples, to check that no rung changes it."""
    return None if root is None else (root.val, snapshot(root.left), snapshot(root.right))


def brute(root):
    """Independent check: group every value by depth, keep the last one of each group."""
    by_depth = {}

    def go(node, d):
        if node:
            by_depth.setdefault(d, []).append(node.val)
            go(node.left, d + 1)
            go(node.right, d + 1)

    go(root, 0)
    return [by_depth[d][-1] for d in sorted(by_depth)]


# ---------- the official LeetCode examples ----------
OFFICIAL = [
    ([1, 2, 3, None, 5, None, 4], [1, 3, 4]),
    ([1, 2, 3, 4, None, None, None, 5], [1, 3, 4, 5]),
    ([1, None, 3], [1, 3]),
    ([], []),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("values,expected", OFFICIAL)
def test_official(rung, values, expected):
    assert rung(from_list(values)) == expected


def test_from_list_builder():
    assert snapshot(from_list([1, None, 3])) == (1, None, (3, None, None))
    assert snapshot(from_list([1, 2, 3, None, 5])) == (1, (2, None, (5, None, None)), (3, None, None))
    assert from_list([]) is None


# ---------- our example, the one the short uses ----------
def test_example_shape():
    t = example_tree()
    assert snapshot(t) == snapshot(from_list([12, 17, 15, 11, 19, None, 20, None, None, 14, 18]))
    assert t.right.left is None and t.right.right.val == 20
    assert t.left.right.left.val == 14 and t.left.right.right.val == 18


@pytest.mark.parametrize("rung", RUNGS)
def test_example(rung):
    assert rung(example_tree()) == [12, 15, 20, 18]


def test_shortcut_misses_the_deep_node():
    assert right_children_only_bug(example_tree()) == [12, 15, 20]    # stops before 18
    assert right_children_only_bug(from_list([1, 2, 3, 4, None, None, None, 5])) == [1, 3]


# ---------- edge cases from the cards ----------
@pytest.mark.parametrize("rung", RUNGS)
def test_edges(rung):
    assert rung(None) == []
    assert rung(Node(7)) == [7]
    assert rung(chain(5)) == [1, 2, 3, 4, 5]                    # a left chain: every node is seen
    assert rung(chain(100)) == list(range(1, 101))
    assert rung(from_list([5, 5, 5])) == [5, 5]                 # values may repeat
    assert rung(from_list([-100, 100, -100])) == [-100, -100]
    full = from_list([1, 2, 3, 4, 5, 6, 7])
    assert rung(full) == [1, 3, 7]                              # a full tree shows one node per level


def test_no_rung_changes_the_tree():
    for rung in RUNGS:
        t = example_tree()
        before = snapshot(t)
        rung(t)
        assert snapshot(t) == before


# ---------- the traces each walk shows ----------
def test_rewalk_trace():
    walks = rewalk_trace(example_tree())
    assert [(d, len(v), k) for d, v, k in walks] == [(0, 1, 12), (1, 3, 15), (2, 6, 20), (3, 8, 18), (4, 8, None)]
    assert walks[2][1] == [12, 17, 11, 19, 15, 20]
    assert rewalk_visits(example_tree()) == 26
    assert last_at_depth(example_tree(), 2).val == 20
    assert last_at_depth(example_tree(), 4) is None


def test_bfs_trace():
    ev = bfs_trace(example_tree())
    assert [(e[1], e[2]) for e in ev if e[0] == "level"] == [(1, [12]), (2, [17, 15]), (3, [11, 19, 20]), (2, [14, 18])]
    assert [e[1] for e in ev if e[0] == "take"] == [12, 17, 15, 11, 19, 20, 14, 18]
    assert [e[1] for e in ev if e[0] == "add"] == [17, 15, 11, 19, 20, 14, 18]
    assert [e[1] for e in ev if e[0] == "see"] == [12, 15, 20, 18]


def test_depth_first_trace():
    tr = depth_first_trace(example_tree())
    assert [v for v, _, _ in tr] == [12, 15, 20, 17, 19, 18, 14, 11]
    assert [v for v, _, kept in tr if kept] == [12, 15, 20, 18]
    assert [d for _, d, _ in tr] == [0, 1, 2, 1, 2, 3, 3, 2]


def test_live_size_bug_on_the_example():
    # in the buggy loop the queue's length changes while the level is read, so the check fires at the wrong node
    assert right_view_live_size_bug(example_tree()) != [12, 15, 20, 18]
    tr = live_size_trace(example_tree())
    assert [v for _, _, v, _ in tr] == [12, 17, 15, 11, 19, 20, 14, 18]
    assert right_view_live_size_bug(example_tree()) == [v for _, _, v, p in tr if p]


# ---------- the sizes on the cost card ----------
def test_cost_numbers():
    assert rewalk_visits(chain(100)) == 5150          # 1 + 2 + ... + 100, and 100 for the empty walk
    assert rewalk_visits(complete_tree(100)) == 320
    for t in chain(100), complete_tree(100):
        assert len(depth_first_trace(t)) == 100
        assert len([e for e in bfs_trace(t) if e[0] == "take"]) == 100


# ---------- random trees ----------
def random_tree(rng, n):
    if n == 0:
        return None
    root = Node(rng.randint(-100, 100))
    free = [(root, "left"), (root, "right")]
    lean = rng.random()
    for _ in range(n - 1):
        # sometimes prefer the newest slots, which makes long chains
        k = len(free) - 1 - rng.randrange(min(2, len(free))) if rng.random() < lean else rng.randrange(len(free))
        parent, side = free.pop(k)
        child = Node(rng.randint(-100, 100))
        setattr(parent, side, child)
        free += [(child, "left"), (child, "right")]
    return root


def test_random_trees():
    rng = random.Random(199)
    sizes = set()
    for _ in range(3000):
        n = rng.randint(0, 100)
        sizes.add(n)
        t = random_tree(rng, n)
        want = brute(t)
        for rung in RUNGS:
            assert rung(t) == want
    assert 0 in sizes and 100 in sizes


def test_memory_numbers():
    assert (most_waiting(chain(100)), deepest_calls(chain(100))) == (1, 100)
    assert (most_waiting(complete_tree(100)), deepest_calls(complete_tree(100))) == (50, 7)


def test_full_tree_of_100_shows_seven():
    assert len(right_view(complete_tree(100))) == 7
    assert len(right_view(chain(100))) == 100

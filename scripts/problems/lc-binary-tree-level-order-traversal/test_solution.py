import random
import sys

import pytest

sys.dont_write_bytecode = True
from solution import (Node, bfs_trace, chain, complete_tree, depth_first_trace, example_tree,  # noqa: E402
                      from_list, from_positions, height, level_order, level_order_depth_first,
                      level_order_no_count_bug, level_order_rewalk, levels_by_position,
                      nodes_at_depth, rewalk_trace, rewalk_visits)

RUNGS = [level_order_rewalk, level_order, level_order_depth_first]


def snapshot(root):
    """The tree as nested tuples, to check that no rung changes it."""
    return None if root is None else (root.val, snapshot(root.left), snapshot(root.right))


# ---------- the official LeetCode examples ----------
OFFICIAL = [
    ([3, 9, 20, None, None, 15, 7], [[3], [9, 20], [15, 7]]),
    ([1], [[1]]),
    ([], []),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("values,expected", OFFICIAL)
def test_official(rung, values, expected):
    assert rung(from_list(values)) == expected


def test_from_list_builder():
    assert snapshot(from_list([3, 9, 20, None, None, 15, 7])) == (3, (9, None, None), (20, (15, None, None), (7, None, None)))
    assert snapshot(from_list([1, None, 2, 3])) == (1, None, (2, (3, None, None), None))
    assert from_list([]) is None


# ---------- our example, the one the short uses ----------
EXAMPLE_LEVELS = [[40], [25, 60], [35, 50, 75], [10, 80]]


@pytest.mark.parametrize("rung", RUNGS)
def test_example(rung):
    assert rung(example_tree()) == EXAMPLE_LEVELS


def test_example_shape():
    t = example_tree()
    assert t.left.left is None and t.left.right.val == 35       # 25 has no left child
    assert t.left.right.left.val == 10 and t.left.right.right is None
    assert t.right.right.right.val == 80 and t.right.right.left is None
    assert snapshot(t) == snapshot(from_list([40, 25, 60, None, 35, 50, 75, 10, None, None, None, None, 80]))
    assert snapshot(t) == snapshot(from_positions({1: 40, 2: 25, 3: 60, 5: 35, 6: 50, 7: 75, 10: 10, 15: 80}))
    assert levels_by_position({1: 40, 2: 25, 3: 60, 5: 35, 6: 50, 7: 75, 10: 10, 15: 80}) == EXAMPLE_LEVELS


# ---------- edge cases from "The problem" and "The rules" ----------
EDGES = [
    (None, []),
    (Node(7), [[7]]),
    (Node(-1000), [[-1000]]),
    (Node(0, Node(1)), [[0], [1]]),                       # only a left child
    (Node(0, None, Node(1)), [[0], [1]]),                 # only a right child
    (Node(5, Node(-3), Node(1000)), [[5], [-3, 1000]]),   # values can be negative
    (Node(1, Node(2, Node(3, Node(4)))), [[1], [2], [3], [4]]),
    (Node(1, Node(2, None, Node(4)), Node(3)), [[1], [2, 3], [4]]),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("root,expected", EDGES)
def test_edges(rung, root, expected):
    assert rung(root) == expected


def test_empty_tree_is_an_empty_list_not_a_list_of_an_empty_list():
    for rung in RUNGS:
        assert rung(None) == []
        assert rung(None) != [[]]


def test_repeated_values_are_fine():
    t = Node(2, Node(2, Node(2)), Node(2))
    for rung in RUNGS:
        assert rung(t) == [[2], [2, 2], [2]]


@pytest.mark.parametrize("rung", RUNGS)
def test_tree_is_not_changed(rung):
    t = example_tree()
    before = snapshot(t)
    rung(t)
    assert snapshot(t) == before


# ---------- limits from "The rules": 2000 nodes ----------
def test_chain_of_2000_nodes_queue():
    out = level_order(chain(2000))
    assert out == [[v] for v in range(1, 2001)]


def test_chain_of_2000_nodes_rewalk():
    # slow by design, about two million visits, but it must still be right
    out = level_order_rewalk(chain(2000))
    assert out == [[v] for v in range(1, 2001)]


def test_chain_of_2000_nodes_breaks_the_recursive_way():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)              # Python's default
    try:
        with pytest.raises(RecursionError):
            level_order_depth_first(chain(2000))
    finally:
        sys.setrecursionlimit(old)


def test_chain_of_800_still_fits_the_recursive_way():
    assert level_order_depth_first(chain(800)) == [[v] for v in range(1, 801)]


def test_balanced_tree_of_2000_nodes_has_eleven_levels():
    root = complete_tree(2000)
    out = level_order(root)
    assert len(out) == 11
    assert [len(lv) for lv in out] == [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 977]
    assert sum(len(lv) for lv in out) == 2000
    assert [v for lv in out for v in lv] == list(range(1, 2001))
    for rung in (level_order_rewalk, level_order_depth_first):
        assert rung(root) == out


# ---------- the traces the walks show ----------
def test_rewalk_trace_on_the_example():
    t = example_tree()
    tr = rewalk_trace(t)
    assert [p[0] for p in tr] == [0, 1, 2, 3, 4]
    assert [p[2] for p in tr] == [[40], [25, 60], [35, 50, 75], [10, 80], []]
    assert [len(p[1]) for p in tr] == [1, 3, 6, 8, 8]
    assert tr[0][1] == [40]
    assert tr[1][1] == [40, 25, 60]
    assert tr[2][1] == [40, 25, 35, 60, 50, 75]
    assert rewalk_visits(t) == 26
    counts = {}
    for _, vis, _ in tr:
        for v in vis:
            counts[v] = counts.get(v, 0) + 1
    assert counts == {40: 5, 25: 4, 60: 4, 35: 3, 50: 3, 75: 3, 10: 2, 80: 2}
    assert sum(counts.values()) == 26


def test_rewalk_trace_matches_the_rung():
    for root in [example_tree(), None, Node(1), chain(5), complete_tree(20)]:
        tr = rewalk_trace(root)
        assert [p[2] for p in tr if p[2]] == level_order_rewalk(root)
        assert tr[-1][2] == []
        for d, vis, found in tr:
            assert found == nodes_at_depth(root, d)


def test_rewalk_cost_on_a_chain_and_a_balanced_tree():
    assert rewalk_visits(chain(2000)) == 2000 * 2001 // 2 + 2000 == 2_003_000
    balanced = rewalk_visits(complete_tree(2000))
    assert 2.5 * 2000 < balanced < 3.5 * 2000       # about three times the nodes: the last two passes each see every node
    assert balanced == 6036
    assert rewalk_visits(None) == 0
    assert rewalk_visits(Node(1)) == 2


def test_bfs_trace_on_the_example():
    ev = bfs_trace(example_tree())
    assert ev == [
        ("level", 1, [40]), ("take", 40), ("add", 25), ("add", 60),
        ("level", 2, [25, 60]), ("take", 25), ("add", 35), ("take", 60), ("add", 50), ("add", 75),
        ("level", 3, [35, 50, 75]), ("take", 35), ("add", 10), ("take", 50), ("take", 75), ("add", 80),
        ("level", 2, [10, 80]), ("take", 10), ("take", 80),
    ]
    assert sum(1 for e in ev if e[0] == "take") == 8 == sum(1 for e in ev if e[0] == "add") + 1


def test_depth_first_trace_on_the_example():
    ev = depth_first_trace(example_tree())
    assert [e[0] for e in ev] == [40, 25, 35, 10, 60, 50, 75, 80]
    assert [e[1] for e in ev] == [0, 1, 2, 3, 1, 2, 2, 3]
    assert [e[2] for e in ev] == [1, 2, 3, 4, 4, 4, 4, 4]


# ---------- the bug the code card warns about ----------
def test_no_count_bug_puts_everything_in_one_list():
    assert level_order_no_count_bug(example_tree()) == [[40, 25, 60, 35, 50, 75, 10, 80]]
    assert level_order_no_count_bug(None) == []


# ---------- random cases against an independent oracle (heap positions) ----------
def random_positions(rng, max_nodes, max_depth):
    vals = {1: rng.randint(-1000, 1000)}
    open_slots = [2, 3]
    target = rng.randint(1, max_nodes)
    while open_slots and len(vals) < target:
        p = open_slots.pop(rng.randrange(len(open_slots)))
        if p.bit_length() - 1 > max_depth:
            continue
        vals[p] = rng.randint(-1000, 1000)
        open_slots += [2 * p, 2 * p + 1]
    return vals


def test_random_trees_against_the_oracle():
    rng = random.Random(102)
    for case in range(1500):
        vals = random_positions(rng, rng.choice([1, 3, 8, 20, 60]), rng.choice([2, 5, 12]))
        root = from_positions(vals)
        want = levels_by_position(vals)
        before = snapshot(root)
        for rung in RUNGS:
            assert rung(root) == want, (case, vals)
        assert snapshot(root) == before


def test_random_skinny_trees():
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(1, 60)
        root = Node(0)
        cur = root
        vals = {1: 0}
        p = 1
        for i in range(1, n):
            side = rng.random() < 0.5
            p = 2 * p + (0 if side else 1)
            node = Node(i)
            vals[p] = i
            if side:
                cur.left = node
            else:
                cur.right = node
            cur = node
        want = levels_by_position(vals)
        assert [len(lv) for lv in want] == [1] * n
        for rung in RUNGS:
            assert rung(root) == want


def test_random_trees_from_lists():
    rng = random.Random(55)
    for _ in range(300):
        n = rng.randint(0, 25)
        vals = [rng.choice([None, rng.randint(-5, 5)]) for _ in range(n)]
        if vals:
            vals[0] = rng.randint(-5, 5)
        root = from_list(vals)
        want = level_order_rewalk(root)
        assert level_order(root) == want == level_order_depth_first(root)


def test_height_helper():
    assert height(example_tree()) == 4 and height(None) == 0 and height(chain(9)) == 9

import random
import sys
from tree_bfs import (Node, level_order, right_view, example_tree, bfs_trace, preorder,
                      right_chain, level_averages, min_depth)

sys.setrecursionlimit(10000)


def brute_levels(root):
    """Independent: recursive walk that groups values by depth."""
    out = []
    def go(n, d):
        if n is None:
            return
        if d == len(out):
            out.append([])
        out[d].append(n.val)
        go(n.left, d + 1)
        go(n.right, d + 1)
    go(root, 0)
    return out


def brute_min_depth(root):
    if root is None:
        return 0
    if not root.left and not root.right:
        return 1
    return 1 + min(brute_min_depth(c) for c in (root.left, root.right) if c)


def random_tree(rng, n):
    if n == 0:
        return None
    nodes = [Node(rng.randint(-9, 9))]
    for _ in range(n - 1):
        while True:
            p = rng.choice(nodes)
            side = rng.choice(("left", "right"))
            if getattr(p, side) is None:
                c = Node(rng.randint(-9, 9))
                setattr(p, side, c)
                nodes.append(c)
                break
    return nodes[0]


def test_example_levels():
    t = example_tree()
    assert level_order(t) == [[5], [2, 9], [7, 4, 6, 1], [3, 8]]


def test_example_right_view():
    t = example_tree()
    assert right_view(t) == [5, 9, 1, 8]
    assert right_chain(t) == [5, 9, 1]  # the shortcut misses 8


def test_example_preorder_mixes_levels():
    assert preorder(example_tree()) == [5, 2, 7, 4, 9, 6, 3, 1, 8]


def test_example_extras():
    t = example_tree()
    assert level_averages(t) == [5, 5.5, 4.5, 5.5]
    assert min_depth(t) == 3
    assert max(len(lv) for lv in level_order(t)) == 4


def test_example_trace():
    ev = bfs_trace(example_tree())
    assert ev == [
        ("level", 1, [5]), ("take", 5), ("add", 2), ("add", 9),
        ("level", 2, [2, 9]), ("take", 2), ("add", 7), ("add", 4), ("take", 9), ("add", 6), ("add", 1),
        ("level", 4, [7, 4, 6, 1]), ("take", 7), ("take", 4), ("take", 6), ("add", 3), ("take", 1), ("add", 8),
        ("level", 2, [3, 8]), ("take", 3), ("take", 8),
    ]
    # arrival order on the queue tape is the level order, flattened
    adds = [5] + [e[1] for e in ev if e[0] == "add"]
    assert adds == [5, 2, 9, 7, 4, 6, 1, 3, 8]


def test_edges():
    assert level_order(None) == [] and right_view(None) == [] and min_depth(None) == 0
    one = Node(4)
    assert level_order(one) == [[4]] and right_view(one) == [4] and min_depth(one) == 1
    # skewed chains, left and right
    left = None
    for v in range(50):
        left = Node(v, left)
    assert level_order(left) == [[v] for v in range(49, -1, -1)]
    assert right_view(left) == list(range(49, -1, -1))
    right = None
    for v in range(50):
        right = Node(v, None, right)
    assert right_view(right) == right_chain(right)


def test_random_against_brute():
    rng = random.Random(8)
    for _ in range(3000):
        t = random_tree(rng, rng.randint(0, 30))
        exp = brute_levels(t)
        assert level_order(t) == exp
        assert right_view(t) == [lv[-1] for lv in exp]
        assert min_depth(t) == brute_min_depth(t)
        assert sorted(preorder(t)) == sorted(v for lv in exp for v in lv)
        ev = bfs_trace(t)
        assert [e[1] for e in ev if e[0] == "level"] == [len(lv) for lv in exp]
        assert [e[1] for e in ev if e[0] == "take"] == [v for lv in exp for v in lv]


from tree_bfs import zigzag, full_tree, max_queue, first_leaf_taken


def test_variants_card():
    t = example_tree()
    assert zigzag(t) == [[5], [9, 2], [7, 4, 6, 1], [8, 3]]
    assert first_leaf_taken(t) == 7
    assert sum([7, 4, 6, 1]) / 4 == 4.5


def test_cost_card():
    t = example_tree()
    ev = bfs_trace(t)
    assert sum(e[0] == "take" for e in ev) == 9 and sum(e[0] == "add" for e in ev) == 8  # plus the root: 9 joins
    f = full_tree(4)
    lv = level_order(f)
    assert [len(x) for x in lv] == [1, 2, 4, 8] and sum(map(len, lv)) == 15
    assert max_queue(f) == 8


def test_random_extras():
    rng = random.Random(9)
    for _ in range(1000):
        t = random_tree(rng, rng.randint(1, 30))
        exp = brute_levels(t)
        assert zigzag(t) == [lv if k % 2 == 0 else lv[::-1] for k, lv in enumerate(exp)]
        assert max_queue(t) <= 2 * max(len(lv) for lv in exp)
        assert max_queue(t) >= max(len(lv) for lv in exp)

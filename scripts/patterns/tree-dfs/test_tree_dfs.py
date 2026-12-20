import random
from tree_dfs import (Node, has_path_sum, all_paths, preorder, inorder, postorder, preorder_stack,
                      path_sum_trace, greedy_bigger_child, tour, stack_trace, example)


# ---------- An independent model: a tree as a dict from path strings ("", "L", "LR", ...) to values ----------

def random_shape(rng, n, lo=-9, hi=9):
    """n nodes, grown by attaching each new node to a random free child slot. Gives one-child nodes,
    long chains and bushy trees."""
    vals = {"": rng.randint(lo, hi)}
    while len(vals) < n:
        free = [p + s for p in vals for s in "LR" if p + s not in vals]
        vals[rng.choice(free)] = rng.randint(lo, hi)
    return vals


def build(vals, p=""):
    if p not in vals:
        return None
    return Node(vals[p], build(vals, p + "L"), build(vals, p + "R"))


def brute_path_sum(vals, target):
    """Every leaf, summed by walking its path string up to the root. No recursion over nodes."""
    if not vals:
        return False
    leaves = [p for p in vals if p + "L" not in vals and p + "R" not in vals]
    return any(sum(vals[p[:k]] for k in range(len(p) + 1)) == target for p in leaves)


def brute_order(vals, kind):
    """Orders by sorting keys: a node's key is its path with L and R mapped to digits, plus a digit
    for the node itself placed before (pre), between (in) or after (post) its subtrees."""
    m = {"pre": ("1", "2", "0"), "in": ("0", "2", "1"), "post": ("0", "1", "2")}[kind]
    tr = str.maketrans("LR", m[0] + m[1])
    return [vals[p] for p in sorted(vals, key=lambda p: p.translate(tr) + m[2])]


def collect(f, root):
    out = []
    f(root, out)
    return out


# ---------- The example in the short ----------

def test_example_path_sum():
    t = example()
    assert has_path_sum(t, 16)
    for s in (7, 9, 16, 20):
        assert has_path_sum(t, s)
    for s in (0, 4, 6, 8, 10, 12, 15, 17, 19, 21):
        assert not has_path_sum(t, s)


def test_example_trace_is_the_walk():
    ok, ev = path_sum_trace(example(), 16)
    assert ok
    assert ev == [
        ("push", 4, 16), ("push", 2, 12), ("push", 1, 10), ("leaf", 1, 10, False), ("pop", 1, False),
        ("push", 3, 10), ("leaf", 3, 10, False), ("pop", 3, False), ("pop", 2, False),
        ("push", 7, 12), ("push", 5, 5), ("leaf", 5, 5, True), ("pop", 5, True),
        ("pop", 7, True), ("pop", 4, True),
    ]
    # nine is never visited: "or" stops at the first success; no call on an empty child happens
    assert all(e[0] != "none" for e in ev)
    assert not any(e[0] == "push" and e[1] == 9 for e in ev)


def test_example_greedy_is_wrong():
    path = greedy_bigger_child(example())
    assert path == [4, 7, 9] and sum(path) == 20
    assert has_path_sum(example(), 16)  # the shortcut says no, but 4 + 7 + 5 = 16


def test_example_orders():
    t = example()
    assert collect(preorder, t) == [4, 2, 1, 3, 7, 5, 9]
    assert collect(inorder, t) == [1, 2, 3, 4, 5, 7, 9]
    assert collect(postorder, t) == [1, 3, 2, 5, 9, 7, 4]
    assert preorder_stack(t) == [4, 2, 1, 3, 7, 5, 9]


def test_example_tour():
    ev = tour(example())
    assert [v for k, v in ev if k == "pre"] == [4, 2, 1, 3, 7, 5, 9]
    assert [v for k, v in ev if k == "in"] == [1, 2, 3, 4, 5, 7, 9]
    assert [v for k, v in ev if k == "post"] == [1, 3, 2, 5, 9, 7, 4]
    assert len(ev) == 21


def test_example_stack_trace():
    st = stack_trace(example())
    assert st == [
        ("start", None, [4]),
        ("pop", 4, []), ("push", 4, [7, 2]),
        ("pop", 2, [7]), ("push", 2, [7, 3, 1]),
        ("pop", 1, [7, 3]), ("push", 1, [7, 3]),
        ("pop", 3, [7]), ("push", 3, [7]),
        ("pop", 7, []), ("push", 7, [9, 5]),
        ("pop", 5, [9]), ("push", 5, [9]),
        ("pop", 9, []), ("push", 9, []),
    ]


# ---------- Edge cases ----------

def test_empty_tree():
    assert not has_path_sum(None, 0)
    assert collect(preorder, None) == [] and collect(inorder, None) == [] and collect(postorder, None) == []
    assert preorder_stack(None) == []


def test_single_node():
    assert has_path_sum(Node(5), 5)
    assert not has_path_sum(Node(5), 0)
    assert has_path_sum(Node(0), 0)


def test_one_child_node_is_not_a_leaf():
    # 1 with only a right child 2: the only root-to-leaf path is 1, 2. The path "1" alone does not count.
    t = Node(1, None, Node(2))
    assert not has_path_sum(t, 1)
    assert has_path_sum(t, 3)
    t = Node(1, Node(2), None)
    assert not has_path_sum(t, 1)
    assert has_path_sum(t, 3)


def test_negatives_no_pruning():
    # the running sum passes the target and comes back: pruning on "too big" would be wrong
    t = Node(5, Node(6, Node(-3)), Node(1))
    assert has_path_sum(t, 8)
    assert has_path_sum(t, 6)
    assert not has_path_sum(t, 11)


def test_chain_tree():
    vals = {"L" * k: 1 for k in range(50)}
    t = build(vals)
    assert has_path_sum(t, 50) and not has_path_sum(t, 49)
    assert collect(preorder, t) == [1] * 50 and preorder_stack(t) == [1] * 50


# ---------- Random cases against the brute force ----------

def test_random_path_sum():
    rng = random.Random(9)
    for _ in range(3000):
        vals = random_shape(rng, rng.randint(1, 14))
        t = build(vals)
        targets = {rng.randint(-30, 30) for _ in range(4)}
        targets |= {sum(vals[p[:k]] for k in range(len(p) + 1)) for p in vals}  # include real path sums
        for s in targets:
            assert has_path_sum(t, s) == brute_path_sum(vals, s), (vals, s)
            ok, ev = path_sum_trace(t, s)
            assert ok == brute_path_sum(vals, s)
            # the trace is a proper stack: pushes and pops balance and nest
            stack = []
            for e in ev:
                if e[0] == "push":
                    stack.append(e[1])
                elif e[0] == "pop":
                    assert stack.pop() == e[1]
            assert stack == []


def test_random_orders():
    rng = random.Random(4)
    for _ in range(2000):
        vals = random_shape(rng, rng.randint(1, 16))
        t = build(vals)
        assert collect(preorder, t) == brute_order(vals, "pre")
        assert collect(inorder, t) == brute_order(vals, "in")
        assert collect(postorder, t) == brute_order(vals, "post")
        assert preorder_stack(t) == brute_order(vals, "pre")
        ev = tour(t)
        for k in ("pre", "in", "post"):
            assert [v for kk, v in ev if kk == k] == brute_order(vals, k)


def test_random_bst_inorder_is_sorted():
    rng = random.Random(7)
    for _ in range(1000):
        keys = rng.sample(range(-100, 100), rng.randint(1, 20))
        root = None
        for k in keys:
            if root is None:
                root = Node(k)
                continue
            n = root
            while True:
                side = "left" if k < n.val else "right"
                if getattr(n, side) is None:
                    setattr(n, side, Node(k))
                    break
                n = getattr(n, side)
        assert collect(inorder, root) == sorted(keys)


def run_all_paths(t, s):
    found = []
    all_paths(t, s, [], found)
    return found


def test_all_paths_example():
    assert run_all_paths(example(), 9) == [[4, 2, 3]]
    assert run_all_paths(example(), 16) == [[4, 7, 5]]
    assert run_all_paths(example(), 8) == []


def test_random_all_paths():
    rng = random.Random(11)
    for _ in range(2000):
        vals = random_shape(rng, rng.randint(1, 14), -3, 3)
        t = build(vals)
        leaves = [p for p in vals if p + "L" not in vals and p + "R" not in vals]
        for s in range(-6, 7):
            want = sorted([vals[p[:k]] for k in range(len(p) + 1)] for p in leaves
                          if sum(vals[p[:k]] for k in range(len(p) + 1)) == s)
            assert sorted(run_all_paths(t, s)) == want

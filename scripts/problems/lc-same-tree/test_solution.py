import random

from solution import (Node, build, height, is_same, is_same_lists, is_same_no_dashes, size,
                      to_tuple, trace_pairs, trace_write, write_out)

RUNGS = [is_same_lists, is_same]


def brute(p, q):
    # independent oracle: the two trees as nested tuples of (value, left, right)
    return to_tuple(p) == to_tuple(q)


def check(a, b, want=None):
    p, q = build(a), build(b)
    truth = brute(p, q)
    if want is not None:
        assert truth == want, (a, b)
    for rung in RUNGS:
        assert rung(p, q) == truth, (rung.__name__, a, b)
        assert rung(q, p) == truth, (rung.__name__, b, a)


def test_official_examples():
    check([1, 2, 3], [1, 2, 3], True)
    check([1, 2], [1, None, 2], False)
    check([1, 2, 1], [1, 1, 2], False)


def test_our_examples():
    check([5, 3, 8, 1, 4], [5, 3, 8, 1, 4], True)    # the match on the cover
    check([5, 3, 8, 1, 4], [5, 3, 8, 1, 6], False)   # the walk: a leaf differs
    check([5, 3, 8, 1, 4], [9, 3, 8, 1, 4], False)   # the roots differ
    check([5, 3], [5, None, 3], False)               # same numbers, different shape
    check([5, 3, 8], [5, 3, 9], False)               # one value differs


def test_edge_cases():
    check([], [], True)                  # two empty trees
    check([], [7], False)                # empty against one node
    check([7], [], False)
    check([7], [7], True)
    check([-4], [-4], True)              # negatives change nothing
    check([-10000], [10000], False)
    check([0], [0], True)
    check([1, 1, 1], [1, 1, 1], True)    # all repeats
    check([1, 1], [1, None, 1], False)   # repeats, different shape
    check([2, 1, 3], [2, 3, 1], False)   # left and right swapped


def test_no_dashes_is_wrong():
    # leaving out the dash for empty spots calls these the same: that is the trap
    p, q = build([5, 3]), build([5, None, 3])
    assert is_same_no_dashes(p, q) is True
    assert is_same_lists(p, q) is False
    assert is_same(p, q) is False
    p, q = build([1, 2]), build([1, None, 2])    # official example 2
    assert is_same_no_dashes(p, q) is True
    assert is_same(p, q) is False


def test_write_out_lists():
    out = []
    write_out(build([5, 3, 8, 1, 4]), out)
    assert out == [5, 3, 1, None, None, 4, None, None, 8, None, None]
    out = []
    write_out(build([5, 3]), out)
    assert out == [5, 3, None, None, None]
    out = []
    write_out(build([5, None, 3]), out)
    assert out == [5, None, 3, None, None]
    assert len(out) == 2 * 2 + 1


def test_list_length_for_100_nodes():
    # 100 nodes write 201 entries, so two trees write 402
    t = build(list(range(1, 101)))
    assert size(t) == 100
    out = []
    write_out(t, out)
    assert len(out) == 201


def test_height_of_100_nodes():
    assert height(build(list(range(1, 101)))) == 7     # a balanced tree of 100 nodes
    chain = None
    for v in range(100):
        chain = Node(v, chain)
    assert size(chain) == 100 and height(chain) == 100  # one long line


def test_walk_trace_mismatch():
    ok, ev = trace_pairs(build([5, 3, 8, 1, 4]), build([5, 3, 8, 1, 6]))
    assert ok is False
    assert ev == [
        ("call", "", 5, 5), ("call", "L", 3, 3), ("call", "LL", 1, 1),
        ("call", "LLL", None, None), ("return", "LLL", None, None, True),
        ("call", "LLR", None, None), ("return", "LLR", None, None, True),
        ("return", "LL", 1, 1, True),
        ("call", "LR", 4, 6), ("return", "LR", 4, 6, False),
        ("return", "L", 3, 3, False),
        ("return", "", 5, 5, False),
    ]
    # the right side of the root, the eights, is never asked
    assert not any(e[2] == 8 for e in ev) and not any(e[1].startswith("R") for e in ev)


def test_walk_trace_shape():
    ok, ev = trace_pairs(build([5, 3]), build([5, None, 3]))
    assert ok is False
    assert ev == [
        ("call", "", 5, 5), ("call", "L", 3, None), ("return", "L", 3, None, False), ("return", "", 5, 5, False),
    ]


def test_walk_trace_match():
    ok, ev = trace_pairs(build([5, 3, 8, 1, 4]), build([5, 3, 8, 1, 4]))
    assert ok is True
    calls = [e for e in ev if e[0] == "call"]
    assert len(calls) == 5 + 6                      # 5 nodes and 6 empty spots, once each
    assert all(e[4] for e in ev if e[0] == "return")


def test_trace_write():
    ev = trace_write(build([5, 3, 8, 1, 4]))
    assert ev == [("node", 5), ("node", 3), ("node", 1), ("empty", 1, "L"), ("empty", 1, "R"),
                  ("node", 4), ("empty", 4, "L"), ("empty", 4, "R"),
                  ("node", 8), ("empty", 8, "L"), ("empty", 8, "R")]
    assert [e for e in ev if e[0] == "node"] and len(ev) == 11


def test_early_exit_visits_less():
    # roots differ: the walk makes one call, the lists still write everything
    ok, ev = trace_pairs(build([5, 3, 8, 1, 4]), build([9, 3, 8, 1, 4]))
    assert ok is False and ev == [("call", "", 5, 9), ("return", "", 5, 9, False)]


# ---------- random pairs ----------

def random_spec(rng, n, lo=-3, hi=3):
    """A random tree with n nodes as nested Nodes."""
    if n == 0:
        return None
    left = rng.randint(0, n - 1)
    return Node(rng.randint(lo, hi), random_spec(rng, left), random_spec(rng, n - 1 - left))


def copy(node):
    return None if node is None else Node(node.val, copy(node.left), copy(node.right))


def nodes_of(node, acc=None):
    acc = [] if acc is None else acc
    if node is not None:
        acc.append(node)
        nodes_of(node.left, acc)
        nodes_of(node.right, acc)
    return acc


def mutate(root, rng):
    """Change a copy a little: a value, a dropped leaf, an added leaf, or a child moved to the other side."""
    root = copy(root)
    if root is None:
        return Node(rng.randint(-3, 3)) if rng.random() < 0.7 else None
    nodes = nodes_of(root)
    kind = rng.choice(["value", "drop", "add", "move", "none"])
    node = rng.choice(nodes)
    if kind == "value":
        node.val += rng.choice([-1, 1])
    elif kind == "drop":
        if node.left is not None and node.left.left is None and node.left.right is None:
            node.left = None
        elif node.right is not None and node.right.left is None and node.right.right is None:
            node.right = None
    elif kind == "add":
        if node.left is None:
            node.left = Node(rng.randint(-3, 3))
        elif node.right is None:
            node.right = Node(rng.randint(-3, 3))
    elif kind == "move":
        node.left, node.right = node.right, node.left
    return root


def test_random_cases_against_oracle():
    rng = random.Random(100)
    trues = falses = 0
    for _ in range(3000):
        n = rng.randint(0, 12)
        p = random_spec(rng, n)
        q = mutate(p, rng) if rng.random() < 0.85 else random_spec(rng, rng.randint(0, 12))
        want = brute(p, q)
        trues += want
        falses += not want
        for rung in RUNGS:
            assert rung(p, q) == want, (rung.__name__, to_tuple(p), to_tuple(q))
        assert trace_pairs(p, q)[0] == want
    # a rung that always said False (or True) must not slip through
    assert trues > 600 and falses > 600, (trues, falses)


def test_no_dashes_fails_sometimes():
    # the no-dash lists are a real trap: over random pairs they are wrong at least once
    rng = random.Random(7)
    wrong = 0
    for _ in range(2000):
        p = random_spec(rng, rng.randint(1, 8))
        q = mutate(p, rng)
        wrong += is_same_no_dashes(p, q) != brute(p, q)
    assert wrong > 0

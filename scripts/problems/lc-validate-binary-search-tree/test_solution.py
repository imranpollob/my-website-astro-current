import random
import sys

import pytest

from math import inf

from solution import (Node, build, scan_count, size, to_tuple, trace_inorder, trace_range, trace_scan,
                      valid, valid_bug, valid_children_only, valid_inorder, valid_scan, values)

RUNGS = [valid_scan, valid, valid_inorder]
LIMIT = 2**31


def oracle(root):
    """Independent check straight from the statement: every number in a node's left subtree is strictly
    smaller, every number in its right subtree strictly bigger. Iterative, so it works on any depth."""
    if root is None:
        return True
    stack = [root]
    while stack:
        n = stack.pop()
        for side, sign in ((n.left, -1), (n.right, 1)):
            if side is None:
                continue
            below = [side]
            while below:
                m = below.pop()
                if (m.val > n.val) != (sign == 1) or m.val == n.val:
                    return False
                below += [c for c in (m.left, m.right) if c]
            stack.append(side)
    return True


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
    check([2, 1, 3], True)
    check([5, 1, 4, None, None, 3, 6], False)


# ---------- our examples (the cover, the walks) ----------
VALID_TREE = [8, 4, 12, 2, 6, 10, 15]
BAD_TREE = [8, 4, 12, 2, 9, 10, 15]     # the six swapped for a nine


def test_our_examples():
    check(VALID_TREE, True)
    check(BAD_TREE, False)
    check([8, 4, 12, 2, 6, 10, 9], False)       # a nine as twelve's right child: smaller than twelve
    check([8, 4, 12, 2, 6, 7, 15], False)       # a seven on the right side of eight: smaller than eight
    check([8, 4, 12, 2, 6, 10, 15, 1, 3, 5, 7, 9, 11, 13, 16], True)   # a full tree of fifteen
    check([8, 4, 12, 2, 6, 10, 15, 1, 3, 5, 7, 9, 11, 13, 14], False)  # fifteen's right child is 14: smaller


# ---------- the edge cases from the rules ----------
def test_single_node():
    check([0], True)
    check([-7], True)


def test_equal_values_are_not_allowed():
    check([1, 1], False)                         # equal on the left
    check([1, None, 1], False)                   # equal on the right
    check([2, 2, 2], False)
    check([5, 3, 8, None, None, 5], False)       # a five far from the root, equal to the root, on its right
    check([5, 3, 8, 1, 5], False)                # a five on the left of the root, equal to it
    check([6, 4, 9, None, 6], False)             # equal to an ancestor, not to its parent


def test_negatives_and_zero():
    check([0, -3, 3], True)
    check([-1, -5, -2], False)
    check([-10, None, -5, None, -2], True)


def test_values_at_the_32_bit_limits():
    check([LIMIT - 1], True)                     # 2**31 - 1
    check([-LIMIT], True)
    check([0, -LIMIT, LIMIT - 1], True)
    check([-LIMIT, None, LIMIT - 1], True)
    check([LIMIT - 1, -LIMIT], True)
    check([LIMIT - 1, LIMIT - 1], False)
    check([-LIMIT, -LIMIT], False)


def test_empty_tree_is_a_valid_tree_for_the_code():
    # the statement has at least one node, but the recursive code stops on an empty spot
    for rung in RUNGS + [valid_children_only]:
        assert rung(None) is True


# ---------- the shortcut and the bug are wrong, on purpose ----------
def test_children_only_is_wrong_on_the_cover():
    t = build(BAD_TREE)
    assert valid_children_only(t) is True and oracle(t) is False
    for rung in RUNGS:
        assert rung(t) is False
    # the official second example fools it too: four is smaller than five, three and six are fine
    t2 = build([5, 1, 4, None, None, 3, 6])
    assert valid_children_only(t2) is False        # four < five on the right: caught
    t3 = build([5, 1, 7, None, None, 3, 8])
    assert valid_children_only(t3) is True and oracle(t3) is False


def test_children_only_is_never_too_strict():
    # it can only miss mistakes, never invent them: on a valid tree it says yes
    rng = random.Random(1)
    for _ in range(300):
        t = make_valid(rng)
        assert valid_children_only(t) is True


def test_int_limit_bug():
    assert valid_bug(build([LIMIT - 1])) is False and valid(build([LIMIT - 1])) is True
    assert valid_bug(build([-LIMIT])) is False and valid(build([-LIMIT])) is True
    assert valid_bug(build([0, -LIMIT, LIMIT - 1])) is False
    assert valid_bug(build([2, 1, 3])) is True


# ---------- random trees against the oracle ----------
def random_shape(n, rng):
    """A random binary tree with n nodes (values still 0)."""
    root = Node(0)
    nodes = [root]
    free = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = free.pop(rng.randrange(len(free)))
        child = Node(0)
        setattr(parent, side, child)
        nodes.append(child)
        free += [(child, "left"), (child, "right")]
    return root, nodes


def inorder_nodes(root):
    out, stack, n = [], [], root
    while stack or n:
        while n:
            stack.append(n)
            n = n.left
        n = stack.pop()
        out.append(n)
        n = n.right
    return out


def make_valid(rng, n=None, spread=1000):
    n = n or rng.randint(1, 14)
    root, _ = random_shape(n, rng)
    vals = sorted(rng.sample(range(-spread, spread), n))
    for node, v in zip(inorder_nodes(root), vals):
        node.val = v
    return root


def mutate(root, rng):
    nodes = inorder_nodes(root)
    kind = rng.randrange(4)
    x = rng.choice(nodes)
    if kind == 0:                                # a random number
        x.val = rng.randint(-1010, 1010)
    elif kind == 1:                              # a copy of another node's number
        x.val = rng.choice(nodes).val
    elif kind == 2:                              # two nodes swap numbers
        y = rng.choice(nodes)
        x.val, y.val = y.val, x.val
    else:                                        # just across an ancestor's number: still fine against the parent
        x.val = rng.choice(nodes).val + rng.choice((-1, 1))
    return root


def make_random_small(rng):
    n = rng.randint(1, 12)
    root, nodes = random_shape(n, rng)
    for node in nodes:
        node.val = rng.randint(0, 6)
    return root


def test_random_trees_against_the_oracle():
    rng = random.Random(98)
    seen = {"valid": 0, "invalid": 0, "trap": 0}
    for i in range(4000):
        kind = i % 4
        if kind == 0:
            t = make_valid(rng)
        elif kind == 1:
            t = mutate(make_valid(rng), rng)
        elif kind == 2:
            t = mutate(mutate(make_valid(rng, spread=8), rng), rng)
        else:
            t = make_random_small(rng)
        truth = oracle(t)
        assert to_tuple(t) == to_tuple(t)
        # the oracle itself agrees with "in order, strictly increasing"
        vs = [n.val for n in inorder_nodes(t)]
        assert truth == all(a < b for a, b in zip(vs, vs[1:])), vs
        for rung in RUNGS:
            assert rung(t) == truth, (rung.__name__, to_tuple(t))
        seen["valid" if truth else "invalid"] += 1
        if valid_children_only(t) and not truth:
            seen["trap"] += 1
    # the random cases must really cover both answers, and the trap
    assert seen["valid"] >= 1000 and seen["invalid"] >= 1000, seen
    assert seen["trap"] >= 200, seen


def test_big_random_valid_and_one_mutation():
    rng = random.Random(7)
    for _ in range(40):
        t = make_valid(rng, rng.randint(200, 600), spread=5000)
        assert all(rung(t) for rung in RUNGS)
        t2 = mutate(t, rng)
        for rung in RUNGS:
            assert rung(t2) == oracle(t2)


# ---------- the exact traces the figures show ----------
def test_walk_trace_on_the_bad_tree():
    ok, ev = trace_range(build(BAD_TREE))
    assert ok is False
    assert ev == [("call", "", 8, -inf, inf), ("call", "L", 4, -inf, 8), ("call", "LL", 2, -inf, 4),
                  ("return", "LL", 2, True), ("call", "LR", 9, 4, 8), ("return", "LR", 9, False),
                  ("return", "L", 4, False), ("return", "", 8, False)]
    assert not any(e[1].startswith("R") for e in ev)         # twelve and below are never asked


def test_walk_trace_on_the_valid_tree():
    ok, ev = trace_range(build(VALID_TREE))
    assert ok is True and len(ev) == 14
    ranges = {e[1]: (e[3], e[4]) for e in ev if e[0] == "call"}
    assert ranges == {"": (-inf, inf), "L": (-inf, 8), "R": (8, inf), "LL": (-inf, 4), "LR": (4, 8),
                      "RL": (8, 12), "RR": (12, inf)}
    for e in ev:
        if e[0] == "call":
            assert e[3] < e[2] < e[4]


def test_scan_trace_on_the_valid_tree():
    t = build(VALID_TREE)
    ev = trace_scan(t)
    assert [(p, v, l, r) for p, v, l, r in ev] == [
        ("", 8, [2, 4, 6], [10, 12, 15]), ("L", 4, [2], [6]), ("LL", 2, [], []), ("LR", 6, [], []),
        ("R", 12, [10], [15]), ("RL", 10, [], []), ("RR", 15, [], [])]
    assert scan_count(t) == 10 == sum(len(l) + len(r) for _, _, l, r in ev)
    # six is looked at twice (by eight, then by four), the leaves twice, the middle nodes once
    looked = {}
    for _, _, l, r in ev:
        for v in l + r:
            looked[v] = looked.get(v, 0) + 1
    assert looked == {2: 2, 4: 1, 6: 2, 10: 2, 12: 1, 15: 2}


def test_inorder_trace():
    ok, ev = trace_inorder(build(VALID_TREE))
    assert ok is True
    pops = [e for e in ev if e[0] == "pop"]
    assert [e[1] for e in pops] == [2, 4, 6, 8, 10, 12, 15] and all(e[3] for e in pops)
    assert [e[1] for e in ev if e[0] == "push"] == [8, 4, 2, 6, 12, 10, 15]
    ok, ev = trace_inorder(build(BAD_TREE))
    assert ok is False
    pops = [e for e in ev if e[0] == "pop"]
    assert [(e[1], e[3]) for e in pops] == [(2, True), (4, True), (9, True), (8, False)]
    assert pops[-1][2] == 9      # eight is not bigger than the nine before it


# ---------- the cost card: the scan does about n squared over two on a long line ----------
def chain(n, side="left"):
    """A long line of n nodes. Left: n, n-1, ..., 1 going down the left. Right: 1, 2, ..., n going down the right."""
    nodes = [Node(0) for _ in range(n)]
    for i in range(n - 1):
        setattr(nodes[i], side, nodes[i + 1])
    for i, node in enumerate(nodes):
        node.val = n - i if side == "left" else i + 1
    return nodes[0]


def test_scan_count_on_a_line():
    for n in (1, 2, 5, 50, 200):
        for side in ("left", "right"):
            t = chain(n, side)
            assert scan_count(t) == n * (n - 1) // 2
            assert oracle(t) is True
    assert 10_000 * 9_999 // 2 == 49_995_000      # the figure's number for ten thousand nodes
    # counted by really running the scan: every comparison valid_scan makes on a valid line
    t = chain(60)

    def counting_scan(node):
        if node is None:
            return 0
        n = len(values(node.left)) + len(values(node.right))
        return n + counting_scan(node.left) + counting_scan(node.right)

    assert counting_scan(t) == scan_count(t) == 60 * 59 // 2


def test_scan_count_matches_on_random_valid_trees():
    rng = random.Random(5)
    for _ in range(200):
        t = make_valid(rng)
        assert scan_count(t) == sum(len(l) + len(r) for _, _, l, r in trace_scan(t))
        # a node is looked at once per ancestor: the sum of the depths
        assert scan_count(t) == sum(len(p) for p, *_ in trace_scan(t))


# ---------- very deep trees (the cost card, the watch out card) ----------
def test_long_line_inorder_needs_no_recursion():
    assert sys.getrecursionlimit() < 5000
    for side in ("left", "right"):
        assert valid_inorder(chain(10_000, side)) is True
    bad = chain(10_000, "right")
    node = bad
    for _ in range(9_000):
        node = node.right
    node.val = 1                                  # a one far down a line that counts up: not bigger than the last
    assert valid_inorder(bad) is False


def test_long_line_overflows_the_recursive_rungs():
    assert sys.getrecursionlimit() < 5000
    with pytest.raises(RecursionError):
        valid(chain(5000))
    with pytest.raises(RecursionError):
        valid_scan(chain(5000))


def test_recursive_range_works_when_the_limit_is_raised():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        for side in ("left", "right"):
            assert valid(chain(10_000, side)) is True
    finally:
        sys.setrecursionlimit(old)


def test_balanced_ten_thousand_is_fourteen_deep():
    # the shortest tree of ten thousand nodes is 14 levels, so the recursive code is fine there
    n = 10_000
    vals = list(range(n))

    def make(lo, hi):
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        return Node(vals[mid], make(lo, mid - 1), make(mid + 1, hi))

    t = make(0, n - 1)
    assert size(t) == n and valid(t) and valid_inorder(t)

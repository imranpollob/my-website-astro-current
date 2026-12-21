import random
import sys

import pytest

from solution import (Node, all_nodes, build, find_run, height, is_same, is_subtree, is_subtree_lists,
                      is_subtree_sized, is_subtree_text_no_marker, paths_of, size, to_tuple, trace_find_run,
                      trace_pairs, trace_sized, trace_sweep, work_each, work_lists, work_sized, write_out)

sys.setrecursionlimit(20000)   # the long-line cases are two thousand calls deep

RUNGS = [is_subtree_lists, is_subtree, is_subtree_sized]


def brute(root, sub):
    # independent oracle: the small tree, as nested tuples, is one of the big tree's subtrees written as nested tuples
    return to_tuple(sub) in {to_tuple(n) for n in all_nodes(root)}


def check(a, b, want=None):
    root, sub = build(a), build(b)
    truth = brute(root, sub)
    if want is not None:
        assert truth == want, (a, b)
    for rung in RUNGS:
        assert rung(root, sub) == truth, (rung.__name__, a, b)
    return truth


def chain(vals):
    root = None
    for v in reversed(vals):
        root = Node(v, root, None)
    return root


# ---------- the examples ----------

def test_official_examples():
    check([3, 4, 5, 1, 2], [4, 1, 2], True)
    check([3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2], False)


EX = [8, 6, 3, 2, 5, 6, 7, None, None, 9, None, 2, 5]    # the example in the short
SUB = [6, 2, 5]


def test_our_examples():
    check(EX, SUB, True)                                  # the cover: the second six matches
    check([8, 6, 3, 2, 5, 6, 7, None, None, 9], SUB, False)     # the same tree without the second six
    check([6, 2, 5, None, None, 9], SUB, False)           # a match on top, an extra node below
    check([6, 2, 5], SUB, True)                           # the whole tree is a subtree of itself
    check([8, 6, 3, 2, 5, 6, 7, None, None, 9, None, 2, 4], SUB, False)   # one number differs
    check([8, 6, 3, 2, 5, 6, 7, None, None, 9, None, 2], SUB, False)      # one node missing


def test_edge_cases():
    check([7], [7], True)                    # one node each
    check([7], [8], False)
    check([7, 7], [7], True)                 # the lower seven is a leaf, and a leaf is a subtree
    check([7, None, 7], [7, 7], False)       # a root with one child: the leaf is too small, the root has no left child
    check([7, 7, 7], [7, 7], False)          # same numbers, only the shape differs
    check([7, 7, 7], [7], True)              # the two leaves match a single node
    check([7, 7, 7], [7, 7, None], False)    # a root with a left child only: no spot has that shape
    check([1, 1, 1, 1], [1, 1, 1], False)    # repeats: sizes 4, 3, 1: [1,1,1,1] is root 1, left 1, right 1, left.left 1
    check([-10000, 10000], [10000], True)    # the smallest and largest values
    check([-4, -4, -4], [-4], True)          # negatives change nothing
    check([2, 1, 3], [2, 3, 1], False)       # left and right swapped
    check([5, 3, None, 3], [3, 3], True)     # a repeat inside a line
    check([12], [2], False)                  # text mixing up 12 and 2 must not count


def test_whole_tree_and_leaves():
    root = build(EX)
    for path, node in paths_of(root):
        # every node's own subtree is a subtree, read off the big tree itself
        for rung in RUNGS:
            assert rung(root, node) is True, (rung.__name__, path)


# ---------- the lists ----------

def test_lists():
    a, b = [], []
    write_out(build(EX), a)
    write_out(build(SUB), b)
    assert a == [8, 6, 2, None, None, 5, 9, None, None, None, 3, 6, 2, None, None, 5, None, None, 7, None, None]
    assert b == [6, 2, None, None, 5, None, None]
    assert len(a) == 2 * 10 + 1 and len(b) == 2 * 3 + 1
    assert find_run(a, b) is True
    assert find_run(a[:11], b) is False
    assert find_run([1], [1, 2]) is False      # a short list cannot hold a longer one


def test_text_without_a_marker_is_wrong():
    root, sub = build([12]), build([2])
    assert brute(root, sub) is False
    assert is_subtree_text_no_marker(root, sub) is True      # "12,#,#" holds "2,#,#"
    assert is_subtree_lists(root, sub) is False              # lists keep 12 and 2 apart
    assert is_subtree(root, sub) is False
    assert is_subtree_sized(root, sub) is False


def test_start_trace():
    a, b = [], []
    write_out(build(EX), a)
    write_out(build(SUB), b)
    ok, ev = trace_find_run(a, b)
    assert ok is True and len(ev) == 12
    assert ev[0] == ("start", 0, 0, False)               # 8 against 6
    assert ev[1] == ("start", 1, 5, False)               # 6, 2, dash, dash, 5 agree, then 9 against a dash
    assert ev[2:11] == [("start", i, 0, False) for i in range(2, 11)]
    assert ev[11] == ("start", 11, 7, True)
    assert [e[1] for e in ev if e[2] == 0] == [0] + list(range(2, 11))
    assert a[1:6] == b[:5] and a[6] == 9 and b[5] is None
    # half the entries are dashes: starts at a dash can never match a list that begins with a number
    assert sum(1 for i in range(len(a)) if a[i] is None) == 11
    assert all(e[2] == 0 for e in ev if a[e[1]] is None)


# ---------- the traces the walks show ----------

def test_sweep_trace():
    ok, ev = trace_sweep(build(EX), build(SUB))
    assert ok is True
    visits = [e for e in ev if e[0] == "visit"]
    assert visits == [("visit", "", 8, False), ("visit", "L", 6, False), ("visit", "LL", 2, False),
                      ("visit", "LR", 5, False), ("visit", "LRL", 9, False), ("visit", "R", 3, False),
                      ("visit", "RL", 6, True)]
    assert [e[1] for e in ev if e[0] == "empty"] == ["LLL", "LLR", "LRLL", "LRLR", "LRR"]
    assert ev[-1] == ("visit", "RL", 6, True)            # stops at the first yes: the seven is never asked
    assert all(e[1] != "RR" for e in ev)


def test_near_miss_trace():
    root = build(EX)
    candidate = root.left                                 # six, with two and five under it, and a nine below the five
    ok, ev = trace_pairs(candidate, build(SUB))
    assert ok is False
    calls = [(e[1], e[2], e[3]) for e in ev if e[0] == "call"]
    assert calls == [("", 6, 6), ("L", 2, 2), ("LL", None, None), ("LR", None, None), ("R", 5, 5), ("RL", 9, None)]
    rets = [(e[1], e[4]) for e in ev if e[0] == "return"]
    assert rets == [("LL", True), ("LR", True), ("L", True), ("RL", False), ("R", False), ("", False)]
    assert ("RR", None, None) not in calls                 # the right of the five is never asked


def test_sized_trace():
    ok, ev = trace_sized(build(EX), build(SUB))
    assert ok is True
    assert [(e[1], e[3]) for e in ev] == [("LL", 1), ("LRL", 1), ("LR", 2), ("L", 4), ("RLL", 1), ("RLR", 1),
                                          ("RL", 3), ("RR", 1), ("R", 5), ("", 10)]
    compared = [e for e in ev if e[4]]
    assert compared == [("count", "RL", 6, 3, True, True)]    # only one spot has three nodes
    assert all(e[5] is None for e in ev if not e[4])


def test_counters_match_the_rungs():
    root, sub = build(EX), build(SUB)
    assert work_lists(root, sub) == (True, 21, 7, 12, 23)
    assert work_each(root, sub) == (True, 12, 18, 11)
    assert work_sized(root, sub) == (True, 21, 1, 7, 3)


# ---------- the cost numbers on the card ----------

def test_cost_numbers_at_the_limits():
    big = chain([1] * 2000)
    sub = chain([1] * 999 + [2])
    assert size(big) == 2000 and size(sub) == 1000 and height(big) == 2000
    w1 = work_lists(big, sub)
    w2 = work_each(big, sub)
    w3 = work_sized(big, sub)
    assert w1 == (False, 4001, 2001, 2001, 1501500)
    assert w2 == (False, 4001, 1501499, 1500500)
    assert w3 == (False, 4001, 1, 1000, 1000)
    for rung in RUNGS:
        assert rung(big, sub) is False
    # the final cost bars count everything each rung touches
    assert w1[1] + w1[2] + w1[4] == 1507502      # entries written, then entry checks
    assert w2[1] + w2[3] == 1504501              # spots visited, then node pairs looked at
    assert w3[1] + w3[4] == 5001                 # spots visited, then node pairs looked at


def test_balanced_and_line_sizes():
    # a hundred nodes write 201 entries
    t = build(list(range(1, 101)))
    out = []
    write_out(t, out)
    assert size(t) == 100 and len(out) == 201


def test_deepest_stack_for_two_thousand_nodes():
    big = chain([1] * 2000)
    assert height(big) == 2000       # one long line is as deep as the tree has nodes


# ---------- random cases ----------

def rand_tree(rng, n, lo, hi):
    """A random binary tree with n nodes and values in lo..hi."""
    if n == 0:
        return None
    nodes = [Node(rng.randint(lo, hi))]
    free = [(nodes[0], "left"), (nodes[0], "right")]
    while len(nodes) < n:
        parent, side = free.pop(rng.randrange(len(free)))
        child = Node(rng.randint(lo, hi))
        setattr(parent, side, child)
        nodes.append(child)
        free += [(child, "left"), (child, "right")]
    return nodes[0]


def copy(node):
    return None if node is None else Node(node.val, copy(node.left), copy(node.right))


def mutate(rng, tree):
    """Change a copy a little: a number, drop a leaf, or hang one new node below a leaf."""
    t = copy(tree)
    nodes = all_nodes(t)
    kind = rng.choice(["value", "drop", "grow"])
    if kind == "value":
        n = rng.choice(nodes)
        n.val += rng.choice([-1, 1])
    elif kind == "drop":
        leaves = [(n, s) for n in nodes for s in ("left", "right") if getattr(n, s) is not None
                  and getattr(n, s).left is None and getattr(n, s).right is None]
        if leaves:
            n, s = rng.choice(leaves)
            setattr(n, s, None)
    else:
        spots = [(n, s) for n in nodes for s in ("left", "right") if getattr(n, s) is None]
        n, s = rng.choice(spots)
        setattr(n, s, Node(rng.randint(1, 2)))
    return t


def test_random_against_brute_force():
    rng = random.Random(572)
    trues = falses = near = 0
    for case in range(3000):
        hi = rng.choice([1, 2, 2, 3, 10])             # tiny ranges make many repeats
        root = rand_tree(rng, rng.randint(1, 25), 1, hi)
        pick = rng.choice(all_nodes(root))
        kind = case % 4
        if kind == 0:
            sub = copy(pick)                            # a real subtree
        elif kind == 1:
            sub = mutate(rng, pick)                     # a real subtree, changed a little
        elif kind == 2:
            sub = rand_tree(rng, rng.randint(1, 6), 1, hi)    # an unrelated small tree
        else:
            sub = rand_tree(rng, rng.randint(1, 12), 1, hi)
        truth = brute(root, sub)
        for rung in RUNGS:
            assert rung(root, sub) == truth, (rung.__name__, to_tuple(root), to_tuple(sub))
        trues += truth
        falses += not truth
        if not truth and kind == 1:
            near += 1
    assert trues > 800 and falses > 800 and near > 200, (trues, falses, near)


def test_random_a_whole_tree_is_a_subtree_of_itself():
    rng = random.Random(100)
    for _ in range(300):
        root = rand_tree(rng, rng.randint(1, 30), 1, 2)
        for rung in RUNGS:
            assert rung(root, copy(root)) is True


@pytest.mark.parametrize("seed", range(5))
def test_sized_does_linear_work(seed):
    # the spots that are compared never sit inside each other, so the compares add up to a few passes over the big tree
    rng = random.Random(seed)
    for _ in range(300):
        root = rand_tree(rng, rng.randint(1, 60), 1, 2)
        sub = rand_tree(rng, rng.randint(1, 8), 1, 2)
        ok, spots, compared, calls, pairs = work_sized(root, sub)
        assert ok == brute(root, sub)
        m, k = size(root), size(sub)
        assert spots == 2 * m + 1
        assert compared <= m // k
        assert calls <= 2 * pairs + compared    # each compare starts one call, and each pair asks at most two more
        assert pairs <= m


def test_each_and_sized_agree_on_more_cases():
    rng = random.Random(7)
    for _ in range(500):
        root = rand_tree(rng, rng.randint(1, 40), 1, 3)
        sub = copy(rng.choice(all_nodes(root))) if rng.random() < 0.5 else rand_tree(rng, rng.randint(1, 5), 1, 3)
        a = work_each(root, sub)[0]
        b = work_sized(root, sub)[0]
        c = work_lists(root, sub)[0]
        assert a == b == c == brute(root, sub)

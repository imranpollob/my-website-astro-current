import itertools
import random
import sys

import pytest

from solution import (Node, as_paths, build, build_tree, build_tree_slices, build_tree_wrong_order, height, inorder_of,
                      preorder_of, size, slices_copied, slices_search_steps, to_tuple, trace_slices, trace_window)

RUNGS = [build_tree_slices, build_tree]
LOW, HIGH = -3000, 3000


def rebuild_all(tree):
    """Run every rung on the two traversals of a tree and check each gives back exactly that tree."""
    pre, ino = preorder_of(tree), inorder_of(tree)
    want = to_tuple(tree)
    for rung in RUNGS:
        got = rung(list(pre), list(ino))
        assert to_tuple(got) == want, (rung.__name__, pre, ino)
        # the rebuilt tree has the same two traversals (the check straight from the statement)
        assert preorder_of(got) == pre and inorder_of(got) == ino
    return want


def check(pre, ino, want=None):
    """Run every rung on given lists. Optionally compare with an expected level order list."""
    for rung in RUNGS:
        got = rung(list(pre), list(ino))
        assert preorder_of(got) == pre and inorder_of(got) == ino, (rung.__name__, pre, ino)
        if want is not None:
            assert to_tuple(got) == to_tuple(build(want)), (rung.__name__, pre, ino)
    return to_tuple(build_tree(list(pre), list(ino)))


# ---------- the official examples ----------
def test_official_examples():
    check([3, 9, 20, 15, 7], [9, 3, 15, 20, 7], [3, 9, 20, None, None, 15, 7])
    check([-1], [-1], [-1])


# ---------- our example (the cover, the walks) ----------
OUR_PRE = [30, 10, 50, 20, 60, 40]
OUR_IN = [50, 10, 20, 30, 60, 40]
OUR_TREE = [30, 10, 60, 50, 20, None, 40]     # level order


def test_our_example():
    want = check(OUR_PRE, OUR_IN, OUR_TREE)
    assert want == (30, (10, (50, None, None), (20, None, None)), (60, None, (40, None, None)))
    t = build(OUR_TREE)
    assert preorder_of(t) == OUR_PRE and inorder_of(t) == OUR_IN
    assert as_paths(build_tree(OUR_PRE, OUR_IN)) == {"": 30, "L": 10, "LL": 50, "LR": 20, "R": 60, "RR": 40}


def test_the_three_node_example_on_the_problem_card():
    # twenty on top, seventy on the left, fifty on the right
    want = check([20, 70, 50], [70, 20, 50], [20, 70, 50])
    assert want == (20, (70, None, None), (50, None, None))


def test_pre_order_alone_is_not_enough():
    # two different trees, the same pre-order: the in-order list tells them apart
    a, b = build([20, 70]), build([20, None, 70])
    assert preorder_of(a) == preorder_of(b) == [20, 70]
    assert inorder_of(a) == [70, 20] and inorder_of(b) == [20, 70]
    assert to_tuple(build_tree([20, 70], [70, 20])) == to_tuple(a)
    assert to_tuple(build_tree([20, 70], [20, 70])) == to_tuple(b)


# ---------- the edge cases from the rules ----------
def test_single_node():
    for v in (0, -1, 7, LOW, HIGH):
        assert check([v], [v]) == (v, None, None)


def test_two_nodes():
    assert check([1, 2], [2, 1]) == (1, (2, None, None), None)
    assert check([1, 2], [1, 2]) == (1, None, (2, None, None))


def test_values_at_the_limits_and_zero():
    check([0, LOW, HIGH], [LOW, 0, HIGH])
    check([HIGH, 0, LOW], [LOW, 0, HIGH])
    check([LOW, HIGH, 0], [LOW, 0, HIGH])


def chain(n, side):
    """A long line of n nodes with the numbers 0..n-1 going down. Returns (preorder, inorder)."""
    pre = list(range(n))
    return (pre, pre[::-1]) if side == "left" else (pre, list(pre))


@pytest.mark.parametrize("side", ["left", "right"])
def test_lines(side):
    for n in (2, 3, 10, 100):
        pre, ino = chain(n, side)
        check(pre, ino)
        t = build_tree(pre, ino)
        assert height(t) == n
        # every node has exactly one child, on the chosen side
        assert set(as_paths(t)) == {("L" if side == "left" else "R") * d for d in range(n)}


def test_a_zigzag_line_and_a_full_tree():
    # root, then right, left, right, left ...: the places alternate
    t = Node(0)
    cur, side = t, "right"
    for v in range(1, 9):
        n = Node(v)
        setattr(cur, side, n)
        cur, side = n, ("left" if side == "right" else "right")
    rebuild_all(t)
    full = build(list(range(1, 16)))
    rebuild_all(full)
    assert height(full) == 4


# ---------- the Watch out bug crashes or builds a wrong tree, on purpose ----------
def test_wrong_order_crashes_on_our_example():
    with pytest.raises(StopIteration):          # it runs out of numbers to read
        build_tree_wrong_order(OUR_PRE, OUR_IN)


def test_wrong_order_is_right_only_when_no_node_has_two_sides():
    # one side only: the order of the two lines does not matter
    for n in (1, 2, 5):
        pre, ino = chain(n, "right")
        assert to_tuple(build_tree_wrong_order(pre, ino)) == to_tuple(build_tree(pre, ino))
    # a node with two sides, and the bug shows (a wrong tree or a crash)
    pre, ino = [2, 1, 3], [1, 2, 3]
    try:
        bad = to_tuple(build_tree_wrong_order(pre, ino))
    except StopIteration:
        bad = None
    assert bad != to_tuple(build_tree(pre, ino))


def has_both_sides(node):
    paths = as_paths(node)
    return any(p + "L" in paths and p + "R" in paths for p in paths)


def test_wrong_order_never_works_once_a_node_has_two_sides():
    rng = random.Random(21)
    crashed = wrong = 0
    for _ in range(600):
        t = random_tree(rng.randint(2, 12), rng)
        pre, ino = preorder_of(t), inorder_of(t)
        try:
            got = to_tuple(build_tree_wrong_order(pre, ino))
        except StopIteration:
            got = None
            crashed += 1
        if has_both_sides(t):
            assert got != to_tuple(t)
            wrong += got is not None
        else:
            assert got == to_tuple(t)
    assert crashed > 100 and wrong + crashed > 300   # it mostly runs out of numbers


def test_wrong_order_on_our_example_reads_ten_for_the_right_side():
    """The Watch out card: after thirty, the right side (window 4 to 6) reads the next root, which is ten.
    Ten sits at in-order place 1, outside that window. It then reads on and runs out."""
    reads = []
    where = {v: i for i, v in enumerate(OUR_IN)}
    roots = iter(OUR_PRE)

    def build(lo, hi):
        if lo == hi:
            return
        v = next(roots)
        reads.append((v, where[v], lo, hi))
        build(where[v] + 1, hi)
        build(lo, where[v])

    with pytest.raises(StopIteration):
        build(0, 6)
    assert reads[:2] == [(30, 3, 0, 6), (10, 1, 4, 6)]
    assert not 4 <= where[10] < 6
    assert [r[0] for r in reads] == OUR_PRE          # all six numbers get used up before the crash


# ---------- random trees against the traversals, and against a brute force ----------
def random_tree(n, rng):
    """A random binary tree with n nodes and different random numbers."""
    vals = rng.sample(range(LOW, HIGH + 1), n)
    root = Node(vals[0])
    free = [(root, "left"), (root, "right")]
    for v in vals[1:]:
        parent, side = free.pop(rng.randrange(len(free)))
        child = Node(v)
        setattr(parent, side, child)
        free += [(child, "left"), (child, "right")]
    return root


def test_random_trees_every_rung_gives_back_the_tree():
    rng = random.Random(105)
    cases = 0
    for i in range(3000):
        n = rng.randint(1, 3) if i % 5 == 0 else rng.randint(1, 40)
        t = random_tree(n, rng)
        rebuild_all(t)
        # the answer is unique: rebuilding gives the very tree we started from, whichever rung
        assert to_tuple(build_tree(preorder_of(t), inorder_of(t))) == to_tuple(t)
        cases += 1
    assert cases >= 1000


def all_trees(vals):
    """Every binary tree that uses exactly the numbers in vals once each, as nested tuples."""
    if not vals:
        yield None
        return
    for i, root in enumerate(vals):
        rest = vals[:i] + vals[i + 1:]
        for k in range(len(rest) + 1):
            for chosen in itertools.combinations(rest, k):
                other = [v for v in rest if v not in chosen]
                for left in all_trees(list(chosen)):
                    for right in all_trees(other):
                        yield (root, left, right)


def tuple_pre(t):
    return [] if t is None else [t[0]] + tuple_pre(t[1]) + tuple_pre(t[2])


def tuple_in(t):
    return [] if t is None else tuple_in(t[1]) + [t[0]] + tuple_in(t[2])


def test_brute_force_over_every_tree_on_a_few_numbers():
    """For small n, list every possible tree on the numbers, keep those matching both lists: exactly one."""
    rng = random.Random(7)
    for n in range(1, 6):
        vals = rng.sample(range(LOW, HIGH + 1), n)
        trees = list(all_trees(vals))
        assert len(set(trees)) == len(trees)
        for _ in range(60 if n >= 4 else 10):
            t = rng.choice(trees)
            pre, ino = tuple_pre(t), tuple_in(t)
            matches = [u for u in trees if tuple_pre(u) == pre and tuple_in(u) == ino]
            assert matches == [t]                     # exactly one tree fits both lists
            for rung in RUNGS:
                assert to_tuple(rung(list(pre), list(ino))) == t, rung.__name__


def test_two_lists_are_unique_but_one_is_not():
    # the statement relies on this: with different numbers, two lists give one tree
    vals = [4, 8, 15, 16]
    trees = list(all_trees(vals))
    pairs = {(tuple(tuple_pre(t)), tuple(tuple_in(t))) for t in trees}
    assert len(pairs) == len(trees)
    assert len({tuple(tuple_pre(t)) for t in trees}) < len(trees)


def test_big_random_trees():
    rng = random.Random(3)
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(20_000)
    try:
        for _ in range(12):
            t = random_tree(rng.randint(500, 1500), rng)
            pre, ino = preorder_of(t), inorder_of(t)
            for rung in RUNGS:
                assert to_tuple(rung(list(pre), list(ino))) == to_tuple(t)
    finally:
        sys.setrecursionlimit(old)


# ---------- the exact traces the figures show ----------
def test_slices_trace_on_our_example():
    ev = trace_slices(OUR_PRE, OUR_IN)
    roots = [(e[1], e[2], e[3], e[4]) for e in ev if e[0] == "root"]
    assert roots == [("", 30, 3, 4), ("L", 10, 1, 2), ("LL", 50, 0, 1), ("LR", 20, 2, 1), ("R", 60, 4, 1), ("RR", 40, 5, 1)]
    assert sum(r[3] for r in roots) == 10 == slices_search_steps(OUR_PRE, OUR_IN)
    calls = {e[1]: (e[2], e[3]) for e in ev if e[0] == "call"}
    assert calls[""] == ((0, 6), (0, 6))
    assert calls["L"] == ((1, 4), (0, 3))            # preorder[1:4] = 10, 50, 20; inorder[0:3] = 50, 10, 20
    assert calls["R"] == ((4, 6), (4, 6))            # preorder[4:6] = 60, 40;     inorder[4:6] = 60, 40
    assert calls["LL"] == ((2, 3), (0, 1)) and calls["LR"] == ((3, 4), (2, 3))
    assert calls["RR"] == ((5, 6), (5, 6))
    assert [e[1] for e in ev if e[0] == "empty"] == ["LLL", "LLR", "LRL", "LRR", "RL", "RRL", "RRR"]
    assert [e[0] for e in ev].count("call") == 13        # six nodes, seven empty spots
    # the pre-order window always has as many numbers as the in-order window
    for pw, iw in calls.values():
        assert pw[1] - pw[0] == iw[1] - iw[0]
    # the cut: after the root, as many pre-order numbers go left as there are in-order numbers left of the root
    assert (calls["L"][0][1] - calls["L"][0][0]) == (3 - 0)
    assert ev[-1] == ("return", "", 30)


def test_window_trace_on_our_example():
    ev = trace_window(OUR_PRE, OUR_IN)
    roots = [(e[1], e[2], e[3], e[4]) for e in ev if e[0] == "root"]
    assert roots == [("", 30, 3, 1), ("L", 10, 1, 2), ("LL", 50, 0, 3), ("LR", 20, 2, 4), ("R", 60, 4, 5), ("RR", 40, 5, 6)]
    calls = {e[1]: (e[2], e[3], e[4]) for e in ev if e[0] == "call"}
    assert calls[""] == (0, 6, 0) and calls["L"] == (0, 3, 1) and calls["LL"] == (0, 1, 2) and calls["LLL"] == (0, 0, 3)
    assert calls["LLR"] == (1, 1, 3) and calls["LR"] == (2, 3, 3) and calls["LRL"] == (2, 2, 4) and calls["LRR"] == (3, 3, 4)
    assert calls["R"] == (4, 6, 4) and calls["RL"] == (4, 4, 5) and calls["RR"] == (5, 6, 5)
    assert calls["RRL"] == (5, 5, 6) and calls["RRR"] == (6, 6, 6)
    assert [e[0] for e in ev].count("call") == 13
    # the roots come out of pre-order in order, one each
    assert [r[1] for r in roots] == OUR_PRE
    # a window of the in-order list holds exactly the numbers of that subtree
    paths = as_paths(build_tree(OUR_PRE, OUR_IN))
    for e in ev:
        if e[0] == "call":
            _, path, lo, hi, _ = e
            sub = [p for p in paths if p.startswith(path)] if lo < hi else []
            assert len(sub) == hi - lo
            assert sorted(OUR_IN[lo:hi]) == sorted(paths[p] for p in sub)


def test_traces_agree_with_the_code():
    rng = random.Random(11)
    for _ in range(300):
        t = random_tree(rng.randint(1, 15), rng)
        pre, ino = preorder_of(t), inorder_of(t)
        ev = trace_window(pre, ino)
        assert [e[2] for e in ev if e[0] == "root"] == pre
        paths = {e[1]: e[2] for e in ev if e[0] == "root"}
        assert paths == as_paths(t)
        ev2 = trace_slices(pre, ino)
        assert {e[1]: e[2] for e in ev2 if e[0] == "root"} == paths
        assert sum(e[4] for e in ev2 if e[0] == "root") == slices_search_steps(pre, ino)


# ---------- the cost cards ----------
def test_search_steps_on_a_left_line_are_n_times_n_plus_one_over_two():
    for n in (1, 2, 5, 50, 200):
        pre, ino = chain(n, "left")
        assert slices_search_steps(pre, ino) == n * (n + 1) // 2
    assert 3000 * 3001 // 2 == 4_501_500           # the figure's number for the biggest allowed tree


def test_search_steps_counted_by_really_running_index():
    """Count the looks of list.index in the real rung, with numbers that count their own comparisons."""
    class Counted(int):
        looks = 0

        def __eq__(self, other):
            Counted.looks += 1
            return int(self) == int(other)

        __hash__ = int.__hash__

    for n in (1, 7, 40):
        pre, ino = chain(n, "left")
        pre, ino = [Counted(v) for v in pre], [Counted(v) for v in ino]
        Counted.looks = 0
        build_tree_slices(pre, ino)
        assert Counted.looks == n * (n + 1) // 2


def test_copies_on_a_left_line_are_n_times_n_minus_one():
    for n in (1, 2, 5, 50):
        pre, ino = chain(n, "left")
        assert slices_copied(pre, ino) == n * (n - 1)
        pre, ino = chain(n, "right")
        assert slices_copied(pre, ino) == n * (n - 1)       # a right line copies just as much, though it searches little
        assert slices_search_steps(pre, ino) == n
    assert 3000 * 2999 == 8_997_000                 # the cost card's number for a line of 3000


def test_copies_counted_by_really_running_the_slices():
    """Wrap the lists so every slice reports its length."""
    class Spy(list):
        copied = 0

        def __getitem__(self, i):
            r = super().__getitem__(i)
            if isinstance(i, slice):
                Spy.copied += len(r)
                return Spy(r)
            return r

    for n, side in ((1, "left"), (9, "left"), (9, "right"), (30, "left")):
        pre, ino = chain(n, side)
        Spy.copied = 0
        build_tree_slices(Spy(pre), Spy(ino))
        assert Spy.copied == n * (n - 1)


def test_a_full_tree_needs_far_fewer_looks_than_a_line():
    t = build(list(range(1, 2**11)))               # a full tree of 2047 nodes in level order
    pre, ino = preorder_of(t), inorder_of(t)
    assert height(t) == 11
    assert slices_search_steps(pre, ino) < 2047 * 11


# ---------- very deep trees (the Watch out card) ----------
def test_a_line_of_three_thousand_goes_too_deep_for_the_default_limit():
    assert sys.getrecursionlimit() < 3000
    for side in ("left", "right"):
        pre, ino = chain(3000, side)
        for rung in RUNGS:
            with pytest.raises(RecursionError):
                rung(list(pre), list(ino))


def test_a_line_of_three_thousand_works_when_the_limit_is_raised():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(10_000)
    try:
        for side in ("left", "right"):
            pre, ino = chain(3000, side)
            for rung in RUNGS:
                t = rung(list(pre), list(ino))
                assert size(t) == 3000 and height(t) == 3000
                assert preorder_of(t) == pre and inorder_of(t) == ino
    finally:
        sys.setrecursionlimit(old)


def test_a_balanced_tree_of_three_thousand_is_twelve_deep():
    n = 3000

    def make(lo, hi):
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        return Node(mid, make(lo, mid - 1), make(mid + 1, hi))

    t = make(0, n - 1)
    assert height(t) == 12
    pre, ino = preorder_of(t), inorder_of(t)
    for rung in RUNGS:                            # fine with the default limit
        assert to_tuple(rung(list(pre), list(ino))) == to_tuple(t)

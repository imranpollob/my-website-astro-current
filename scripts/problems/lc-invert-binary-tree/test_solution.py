import random
import sys

sys.setrecursionlimit(5000)

from solution import (Node, build, copy_trace, example, invert_bug, invert_copy, invert_stack,
                      invert_top_only, invert_trace, invert_tree, nodes_of, paths, stack_trace, to_list)

RUNGS = [invert_copy, invert_tree, invert_stack]


def flip(path):
    return path.translate(str.maketrans("LR", "RL"))


def brute(level):
    """Straight from the statement: the node at every path ends up at the path with L and R exchanged."""
    return {flip(p): v for p, v in paths(build(level)).items()}


def run(rung, level):
    return rung(build(level))


def check(level):
    want = brute(level)
    for rung in RUNGS:
        got = run(rung, level)
        assert paths(got) == want, (rung.__name__, level)
        assert len(nodes_of(got)) == len(want)


def test_official_examples():
    assert to_list(run(invert_tree, [4, 2, 7, 1, 3, 6, 9])) == [4, 7, 2, 9, 6, 3, 1]
    assert to_list(run(invert_tree, [2, 1, 3])) == [2, 3, 1]
    assert run(invert_tree, []) is None
    for rung in RUNGS:
        assert to_list(run(rung, [4, 2, 7, 1, 3, 6, 9])) == [4, 7, 2, 9, 6, 3, 1]
        assert to_list(run(rung, [2, 1, 3])) == [2, 3, 1]
        assert to_list(run(rung, [])) == []
    check([4, 2, 7, 1, 3, 6, 9])
    check([2, 1, 3])
    check([])


def test_our_example():
    # the tree the short draws, and its mirror
    assert to_list(example()) == [8, 12, 6, 10, 15, None, 11]
    for rung in RUNGS:
        assert to_list(run(rung, [8, 12, 6, 10, 15, None, 11])) == [8, 6, 12, 11, None, 15, 10]
    check([8, 12, 6, 10, 15, None, 11])


def test_edge_cases():
    check([])
    check([0])
    check([-100])
    check([1, 2])                      # only a left child
    check([1, None, 2])                # only a right child
    check([1, 2, None, 3, None, 4])    # a chain going left
    check([1, None, 2, None, 3])       # a chain going right
    check([5, 5, 5, 5, 5, 5, 5])       # all equal
    check([-1, -2, 0, 100, -100])
    assert to_list(run(invert_tree, [1, 2])) == [1, None, 2]
    assert to_list(run(invert_tree, [1, None, 2])) == [1, 2]


def test_empty_returns_none():
    for rung in RUNGS + [invert_top_only, invert_bug]:
        assert rung(None) is None


def test_single_node_is_itself():
    for rung in (invert_tree, invert_stack):
        a = Node(9)
        assert rung(a) is a and a.left is None and a.right is None


def test_in_place_rungs_keep_the_same_nodes():
    for rung in (invert_tree, invert_stack):
        root = build([8, 12, 6, 10, 15, None, 11])
        before = {id(n) for n in nodes_of(root)}
        out = rung(root)
        assert out is root
        assert {id(n) for n in nodes_of(out)} == before


def test_copy_makes_new_nodes_and_leaves_the_original():
    root = build([8, 12, 6, 10, 15, None, 11])
    before_list = to_list(root)
    before = {id(n) for n in nodes_of(root)}
    out = invert_copy(root)
    assert to_list(root) == before_list
    assert {id(n) for n in nodes_of(out)}.isdisjoint(before)
    assert len(nodes_of(out)) == 6


def test_invert_twice_is_the_original():
    for rung in RUNGS:
        for level in ([8, 12, 6, 10, 15, None, 11], [1, 2, 3, 4], [], [7]):
            assert to_list(rung(rung(build(level)))) == to_list(build(level))


def test_top_only_is_not_enough():
    out = invert_top_only(example())
    assert to_list(out) == [8, 6, 12, None, 11, 10, 15]           # the sides of the top swapped
    assert to_list(out) != [8, 6, 12, 11, None, 15, 10]           # but not the mirror
    # 12 still has 10 on its left and 15 on its right
    assert (out.right.val, out.right.left.val, out.right.right.val) == (12, 10, 15)
    assert (out.left.val, out.left.left, out.left.right.val) == (6, None, 11)


def test_the_bug_is_wrong_on_the_example():
    out = invert_bug(example())
    assert out.val == 8
    assert out.left is out.right                 # both sides are the same subtree
    assert out.left.val == 6
    assert 12 not in paths(out).values()          # the old left side is lost
    assert paths(out) != brute([8, 12, 6, 10, 15, None, 11])


def test_walk_trace():
    # the order the recursive walk shows: down to the leaves, swap on the way back
    got = invert_trace(example())
    want = [("push", 8), ("push", 12), ("push", 10), ("swap", 10), ("pop", 10),
            ("push", 15), ("swap", 15), ("pop", 15), ("swap", 12), ("pop", 12),
            ("push", 6), ("push", 11), ("swap", 11), ("pop", 11), ("swap", 6), ("pop", 6),
            ("swap", 8), ("pop", 8)]
    assert got == want
    # the trace also inverts the tree
    root = example()
    invert_trace(root)
    assert to_list(root) == [8, 6, 12, 11, None, 15, 10]
    # the real swaps (nodes with a child) happen at 12, 6 and 8, in that order
    real = [v for k, v in want if k == "swap" and v in (12, 6, 8)]
    assert real == [12, 6, 8]


def test_copy_trace():
    got = copy_trace(example())
    want = [(8, ""), (6, "L"), (11, "LL"), (12, "R"), (15, "RL"), (10, "RR")]
    assert got == want
    # each (value, path) lands where the mirrored tree has it
    assert {p: v for v, p in got} == paths(invert_copy(example()))


def test_stack_trace():
    got = stack_trace(example())
    want = [("push", 8), ("pop", 8), ("swap", 8), ("push", 6), ("push", 12),
            ("pop", 12), ("swap", 12), ("push", 15), ("push", 10),
            ("pop", 10), ("swap", 10), ("pop", 15), ("swap", 15),
            ("pop", 6), ("swap", 6), ("push", 11), ("pop", 11), ("swap", 11)]
    assert got == want
    root = example()
    stack_trace(root)
    assert to_list(root) == [8, 6, 12, 11, None, 15, 10]


def random_level(rng, n):
    """A random tree of exactly n nodes, as a level-order list."""
    if n == 0:
        return []
    root = Node(rng.randint(-100, 100))
    slots = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = slots.pop(rng.randrange(len(slots)))
        child = Node(rng.randint(-100, 100))
        setattr(parent, side, child)
        slots += [(child, "left"), (child, "right")]
    return to_list(root)


def test_random_against_brute():
    rng = random.Random(226)
    for _ in range(1500):
        check(random_level(rng, rng.randint(0, 100)))


def test_random_duplicates_and_small():
    rng = random.Random(7)
    for _ in range(600):
        level = random_level(rng, rng.randint(0, 8))
        level = [None if v is None else v % 3 for v in level]
        check(level)


def chain(n, side):
    root = Node(0)
    cur = root
    for i in range(1, n):
        nxt = Node(i)
        setattr(cur, side, nxt)
        cur = nxt
    return root


def test_one_hundred_node_chains():
    for side in ("left", "right"):
        for rung in RUNGS:
            root = chain(100, side)
            want = {flip(p): v for p, v in paths(root).items()}
            assert paths(rung(root)) == want

import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (EXAMPLE, balanced, build, example, find, find_path_anywhere, height, insert_all,  # noqa: E402
                      lca_bug_first_is_smaller, lca_search_all, lca_two_paths, lca_walk, line, order_trace,
                      path_by_order, search_trace, search_visits, size, walk_trace)

RUNGS = [lca_search_all, lca_two_paths, lca_walk]


def brute(root, p, q):
    """The definition, kept apart from every rung and blind to the order: climb from q until you reach
    a node that is p or above p."""
    parent, stack = {root: None}, [root]
    while stack:
        node = stack.pop()
        for kid in (node.left, node.right):
            if kid:
                parent[kid] = node
                stack.append(kid)
    above_p, n = set(), p
    while n:
        above_p.add(n)
        n = parent[n]
    n = q
    while n not in above_p:
        n = parent[n]
    return n


def run(fn, root, a, b):
    return fn(root, find(root, a), find(root, b)).val


def rand_bst(rng, n):
    vals = rng.sample(range(-1000, 1000), n)
    shape = rng.random()
    if shape < 0.15:
        vals.sort()                      # a line to the right
    elif shape < 0.3:
        vals.sort(reverse=True)          # a line to the left
    return insert_all(vals), vals


# ---------- the official examples ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_official_examples(fn):
    t = build([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5])
    assert run(fn, t, 2, 8) == 6
    assert run(fn, t, 2, 4) == 2
    t = build([2, 1])
    assert run(fn, t, 2, 1) == 2


# ---------- the example the short walks through ----------
def test_builder():
    t = example()
    assert (t.val, t.left.val, t.right.val) == (20, 8, 30)
    assert (t.left.left.val, t.left.right.val, t.right.left.val, t.right.right.val) == (4, 12, 24, 36)
    assert (t.left.right.left.val, t.left.right.right.val) == (10, 14)
    assert t.left.left.left is None and t.left.left.right is None and t.right.left.left is None
    assert size(t) == 9 and height(t) == 4


EX_CASES = [(10, 14, 12), (4, 10, 8), (12, 14, 12), (4, 36, 20), (24, 36, 30), (10, 24, 20), (8, 14, 8),
            (20, 10, 20), (14, 10, 12), (36, 4, 20), (4, 8, 8), (8, 30, 20)]


@pytest.mark.parametrize("fn", RUNGS)
@pytest.mark.parametrize("a,b,want", EX_CASES)
def test_example_queries(fn, a, b, want):
    assert run(fn, example(), a, b) == want


def test_every_pair_of_the_example():
    t = example()
    vals = [v for v in EXAMPLE if v is not None]
    for a in vals:
        for b in vals:
            if a != b:
                want = brute(t, find(t, a), find(t, b))
                for fn in RUNGS:
                    assert fn(t, find(t, a), find(t, b)) is want


def test_the_answer_is_the_node_itself():
    t = example()
    for fn in RUNGS:
        assert fn(t, find(t, 10), find(t, 14)) is t.left.right


# ---------- edge cases from the rules ----------
@pytest.mark.parametrize("fn", RUNGS)
def test_edges(fn):
    t = build([2, 1])
    assert fn(t, t, t.left) is t and fn(t, t.left, t) is t     # the smallest tree: two nodes
    t = build([2, 1, 3])
    assert run(fn, t, 1, 3) == 2 and run(fn, t, 3, 1) == 2
    t = build([-10 ** 9, None, 10 ** 9])                       # the extreme values
    assert run(fn, t, -10 ** 9, 10 ** 9) == -10 ** 9
    t = line(50)
    assert run(fn, t, 49, 50) == 49 and run(fn, t, 1, 50) == 1 and run(fn, t, 50, 30) == 30


# ---------- every rung against the definition ----------
def test_random_trees():
    rng = random.Random(2026)
    for _ in range(1500):
        t, vals = rand_bst(rng, rng.randint(2, 40))
        for _ in range(3):
            a, b = rng.sample(vals, 2)
            p, q = find(t, a), find(t, b)
            want = brute(t, p, q)
            for fn in RUNGS:
                assert fn(t, p, q) is want, (fn.__name__, a, b)


def test_random_trees_second_seed():
    rng = random.Random(11)
    for _ in range(1000):
        t, vals = rand_bst(rng, rng.randint(2, 30))
        a, b = rng.sample(vals, 2)
        p, q = find(t, a), find(t, b)
        want = brute(t, p, q)
        assert all(fn(t, p, q) is want for fn in RUNGS)


def test_balanced_trees():
    t = balanced(1, 1000)
    rng = random.Random(5)
    for _ in range(300):
        a, b = rng.sample(range(1, 1001), 2)
        p, q = find(t, a), find(t, b)
        want = brute(t, p, q)
        assert all(fn(t, p, q) is want for fn in RUNGS)


# ---------- the traces the figures show ----------
def test_search_all_trace():
    t = example()
    assert search_trace(t, 10) == [("visit", 20), ("visit", 8), ("visit", 4), ("back", 4),
                                   ("visit", 12), ("visit", 10), ("found", 10)]
    assert search_trace(t, 14) == [("visit", 20), ("visit", 8), ("visit", 4), ("back", 4),
                                   ("visit", 12), ("visit", 10), ("back", 10), ("visit", 14), ("found", 14)]
    assert search_visits(t, 10) == 5 and search_visits(t, 14) == 6


def test_search_trace_matches_the_code():
    rng = random.Random(7)
    for _ in range(300):
        t, vals = rand_bst(rng, rng.randint(2, 25))
        a = rng.choice(vals)
        ev = search_trace(t, a)
        assert len([e for e in ev if e[0] == "visit"]) == search_visits(t, a)
        path = []
        find_path_anywhere(t, a, path)
        stack = []
        for kind, v in ev:   # replaying visits and back-ups leaves exactly the path
            if kind == "visit":
                stack.append(v)
            elif kind == "back":
                assert stack.pop() == v
        assert stack == [n.val for n in path] and path[-1].val == a


def test_order_paths_trace():
    t = example()
    assert order_trace(t, 10) == [(20, "left"), (8, "right"), (12, "left"), (10, "found")]
    assert order_trace(t, 14) == [(20, "left"), (8, "right"), (12, "right"), (14, "found")]
    assert [n.val for n in path_by_order(t, 10)] == [20, 8, 12, 10]
    assert [n.val for n in path_by_order(t, 14)] == [20, 8, 12, 14]


def test_walk_traces():
    t = example()
    p, q = find(t, 10), find(t, 14)
    assert walk_trace(t, p, q) == [(20, "left"), (8, "right"), (12, "stop")]
    assert walk_trace(t, q, p) == walk_trace(t, p, q)
    assert walk_trace(t, find(t, 12), find(t, 14)) == [(20, "left"), (8, "right"), (12, "stop")]
    assert walk_trace(t, find(t, 4), find(t, 36)) == [(20, "stop")]
    assert walk_trace(t, find(t, 4), find(t, 10)) == [(20, "left"), (8, "stop")]
    assert walk_trace(t, find(t, 24), find(t, 36)) == [(20, "right"), (30, "stop")]


def test_walk_trace_matches_the_code():
    rng = random.Random(3)
    for _ in range(500):
        t, vals = rand_bst(rng, rng.randint(2, 30))
        a, b = rng.sample(vals, 2)
        p, q = find(t, a), find(t, b)
        steps = walk_trace(t, p, q)
        assert steps[-1][1] == "stop" and steps[-1][0] == lca_walk(t, p, q).val
        assert all(s[1] != "stop" for s in steps[:-1])


def test_paths_share_exactly_the_top():
    t = example()
    pa, pb = path_by_order(t, 10), path_by_order(t, 14)
    assert [n.val for n in pa][:3] == [n.val for n in pb][:3] == [20, 8, 12] and pa[3] is not pb[3]


# ---------- the cost card ----------
def test_walk_steps_are_at_most_the_height():
    rng = random.Random(9)
    for _ in range(300):
        t, vals = rand_bst(rng, rng.randint(2, 40))
        a, b = rng.sample(vals, 2)
        assert len(walk_trace(t, find(t, a), find(t, b))) <= height(t)


def test_cost_numbers_at_a_hundred_thousand_nodes():
    n = 100_000
    t = balanced(1, n)
    assert size(t) == n and height(t) == 17            # 2**16 = 65,536 <= 100,000 < 2**17
    steps = len(walk_trace(t, find(t, n - 1), find(t, n)))
    assert steps <= 17
    v_p, v_q = search_visits(t, n - 1), search_visits(t, n)
    assert v_p + v_q <= 2 * n and v_p + v_q > 190_000   # searching the whole tree: close to 200,000 visits
    assert len(path_by_order(t, n - 1)) <= 17 and len(path_by_order(t, n)) <= 17


def test_a_line_of_a_hundred_thousand():
    n = 100_000
    t = line(n)
    assert height(t) == n
    p, q = find(t, n - 1), find(t, n)
    assert lca_walk(t, p, q) is p                      # a loop: no recursion, no overflow
    assert lca_two_paths(t, p, q) is p
    assert len(walk_trace(t, p, q)) == n - 1


def test_search_all_overflows_on_a_tall_line():
    assert sys.getrecursionlimit() < 5000
    t = line(5000)
    with pytest.raises(RecursionError):
        lca_search_all(t, find(t, 4999), find(t, 5000))


def test_search_all_works_when_the_limit_is_raised():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        t = line(5000)
        assert lca_search_all(t, find(t, 4999), find(t, 5000)).val == 4999
    finally:
        sys.setrecursionlimit(old)


# ---------- the watch out card ----------
def test_first_is_smaller_bug():
    t = build([2, 1])
    p, q = t, t.left                                   # official example three: p is 2, q is 1
    assert lca_walk(t, p, q) is t
    assert lca_bug_first_is_smaller(t, p, q) is None   # left to 1, then right to nothing
    assert lca_bug_first_is_smaller(t, q, p) is t      # fine when the first happens to be the smaller
    rng = random.Random(5)
    wrong = 0
    for _ in range(300):
        t, vals = rand_bst(rng, rng.randint(2, 30))
        a, b = rng.sample(vals, 2)
        p, q = find(t, a), find(t, b)
        if a < b:
            assert lca_bug_first_is_smaller(t, p, q) is lca_walk(t, p, q)
        else:
            wrong += lca_bug_first_is_smaller(t, p, q) is not lca_walk(t, p, q)
    assert wrong > 0

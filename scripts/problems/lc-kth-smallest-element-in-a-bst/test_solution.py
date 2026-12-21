import math
import random
import sys

import pytest

from solution import (Node, as_paths, build, build_bst, delete, height, in_order, insert, kth_bug, kth_by_size,
                      kth_in_order, kth_sort, kth_stop, size_of, sizes_by_path, trace_by_size, trace_in_order,
                      trace_sort, trace_stop)

RUNGS = [kth_sort, kth_in_order, kth_stop, kth_by_size]


def oracle(root, k):
    """Independent of every rung: gather every number with a plain stack, sort, count from one."""
    nums, stack = [], [root]
    while stack:
        n = stack.pop()
        if n is None:
            continue
        nums.append(n.val)
        stack += [n.left, n.right]
    return sorted(nums)[k - 1]


def check(spec, k, want=None):
    t = build(spec)
    truth = oracle(t, k)
    if want is not None:
        assert truth == want, (spec, k)
    for rung in RUNGS:
        assert rung(t, k) == truth, (rung.__name__, spec, k)
    return truth


# ---------- the official examples ----------
def test_official_examples():
    check([3, 1, 4, None, 2], 1, 1)
    check([5, 3, 6, 2, 4, None, None, 1], 3, 3)


# ---------- our example (the cover, the walks) ----------
OURS = [20, 10, 30, 5, 15, None, 40, 2]
SORTED = [2, 5, 10, 15, 20, 30, 40]


def test_our_example_every_k():
    for k, want in enumerate(SORTED, start=1):
        check(OURS, k, want)


def test_our_example_shape():
    t = build(OURS)
    assert as_paths(t) == {"": 20, "L": 10, "R": 30, "LL": 5, "LR": 15, "RR": 40, "LLL": 2}
    assert in_order(t) == SORTED
    assert sizes_by_path(t) == {"": 7, "L": 4, "R": 2, "LL": 2, "LR": 1, "RR": 1, "LLL": 1}


# ---------- the edge cases from the rules ----------
def test_single_node():
    check([0], 1, 0)
    check([10000], 1, 10000)


def test_k_one_is_the_smallest_and_k_n_the_biggest():
    t = build(OURS)
    for rung in RUNGS:
        assert rung(t, 1) == 2
        assert rung(t, 7) == 40


def test_lines_leaning_either_way():
    left = build_bst(list(range(50, 0, -1)))      # each new number is smaller: one long line down the left
    right = build_bst(list(range(1, 51)))         # one long line down the right
    for k in (1, 2, 25, 49, 50):
        for t in (left, right):
            assert [r(t, k) for r in RUNGS] == [k] * 4


def test_values_start_at_zero():
    check([0, None, 1], 1, 0)
    check([1, 0], 1, 0)


def test_duplicates_count_separately():
    t = build_bst([5, 3, 5, 5, 8, 3])             # equal goes right
    assert in_order(t) == [3, 3, 5, 5, 5, 8]
    for k, want in enumerate([3, 3, 5, 5, 5, 8], start=1):
        assert [r(t, k) for r in RUNGS] == [want] * 4


def test_deep_line_needs_no_recursion():
    n = 10_000
    right = Node(n)
    for v in range(n - 1, 0, -1):                  # built from the bottom, so no deep calls here
        right = Node(v, None, right)
    left = Node(1)
    for v in range(2, n + 1):
        left = Node(v, left, None)
    assert height(right) == height(left) == n
    for t in (left, right):
        assert kth_stop(t, 3) == 3 and kth_stop(t, n) == n
        assert kth_by_size(t, 1) == 1 and kth_by_size(t, n) == n
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    try:
        with pytest.raises(RecursionError):
            kth_in_order(left, 3)
        with pytest.raises(RecursionError):
            kth_sort(right, 3)
    finally:
        sys.setrecursionlimit(old)


# ---------- the exact traces the walks show ----------
def test_trace_sort():
    order, srt, ans = trace_sort(build(OURS), 3)
    assert order == [20, 10, 5, 2, 15, 30, 40]
    assert srt == SORTED and ans == 10


def test_trace_in_order():
    assert trace_in_order(build(OURS)) == SORTED


def test_trace_stop():
    ev = trace_stop(build(OURS), 3)
    assert ev == [("push", 20), ("push", 10), ("push", 5), ("push", 2),
                  ("pop", 2, 2), ("pop", 5, 1), ("pop", 10, 0), ("answer", 10)]


def test_trace_stop_when_k_is_the_last():
    ev = trace_stop(build(OURS), 7)
    assert ev[-1] == ("answer", 40)
    assert [e[1] for e in ev if e[0] == "pop"] == SORTED


def test_trace_by_size():
    t = build(OURS)
    assert trace_by_size(t, 4) == [("at", 20, 4, 4), ("go", "L", 4), ("at", 10, 2, 4), ("go", "R", 1),
                                   ("at", 15, 0, 1), ("answer", 15)]
    assert trace_by_size(t, 6) == [("at", 20, 4, 6), ("go", "R", 1), ("at", 30, 0, 1), ("answer", 30)]
    assert trace_by_size(t, 3) == [("at", 20, 4, 3), ("go", "L", 3), ("at", 10, 2, 3), ("answer", 10)]


def test_stop_never_reads_the_rest():
    """With k = 3 the walk never pops 15, 20, 30 or 40."""
    popped = [e[1] for e in trace_stop(build(OURS), 3) if e[0] == "pop"]
    assert popped == [2, 5, 10]


# ---------- the Watch out bug ----------
def test_off_by_one_bug():
    t = build(OURS)
    assert kth_bug(t, 3) == 15            # the fourth smallest, not the third
    assert kth_stop(t, 3) == 10
    with pytest.raises(IndexError):
        kth_bug(t, 7)                     # k equal to the node count runs off the end


# ---------- the costs the cost card quotes ----------
def balanced(lo, hi):
    if lo > hi:
        return None
    mid = (lo + hi) // 2
    return Node(mid, balanced(lo, mid - 1), balanced(mid + 1, hi))


def test_cost_numbers():
    t = balanced(1, 10_000)
    assert height(t) == 14
    for k in (1, 3, 5000, 10_000):
        pushes = sum(1 for e in trace_stop(t, k) if e[0] == "push")
        pops = sum(1 for e in trace_stop(t, k) if e[0] == "pop")
        assert pops == k
        assert pushes <= height(t) + k
    ev = trace_stop(t, 3)                         # k = 3 on a balanced tree: 14 pushes and 3 pops, 17 steps
    assert sum(e[0] == "push" for e in ev) == 14 and sum(e[0] == "pop" for e in ev) == 3
    ev = trace_stop(t, 5000)                      # a middle k: about half the tree
    assert sum(e[0] == "push" for e in ev) == 5000
    assert round(10_000 * math.log2(10_000)) == 132_877
    steps = [e for e in trace_by_size(t, 5000) if e[0] == "at"]
    assert len(steps) <= height(t)


# ---------- sizes stay right while the tree changes ----------
def check_sizes(node):
    if node is None:
        return 0
    assert node.size == 1 + check_sizes(node.left) + check_sizes(node.right)
    return node.size


def test_sizes_after_insert_and_delete():
    rng = random.Random(7)
    root, live = None, []
    for _ in range(400):
        if live and rng.random() < 0.4:
            v = rng.choice(live)
            live.remove(v)
            root = delete(root, v)
        else:
            v = rng.randrange(60)
            live.append(v)
            root = insert(root, v)
        assert check_sizes(root) == len(live)
        assert in_order(root) == sorted(live)
        if live:
            k = rng.randrange(1, len(live) + 1)
            assert kth_by_size(root, k) == sorted(live)[k - 1] == kth_stop(root, k)


# ---------- at least 1,000 random cases, every rung against the oracle ----------
def random_bst(rng):
    n = rng.randint(1, 40)
    hi = rng.choice([5, 20, 10_000])                 # small ranges give many duplicates
    return build_bst([rng.randint(0, hi) for _ in range(n)]), n


def test_random_cases():
    rng = random.Random(230)
    for _ in range(2000):
        root, n = random_bst(rng)
        k = rng.randint(1, n)
        truth = oracle(root, k)
        assert in_order(root) == sorted(in_order(root))
        for rung in RUNGS:
            assert rung(root, k) == truth, (rung.__name__, in_order(root), k)
        pushes = sum(1 for e in trace_stop(root, k) if e[0] == "push")
        assert pushes <= height(root) + k


def test_random_trees_not_built_by_insert():
    """Level order trees from build(), checked by the oracle, to avoid testing insert only."""
    rng = random.Random(231)
    for _ in range(300):
        vals = rng.sample(range(0, 200), rng.randint(1, 15))
        root = build_bst(vals)
        spec = level_order(root)
        again = build(spec)
        k = rng.randint(1, len(vals))
        assert all(r(again, k) == sorted(vals)[k - 1] for r in RUNGS)


def level_order(root):
    out, queue = [], [root]
    while queue:
        n = queue.pop(0)
        out.append(None if n is None else n.val)
        if n is not None:
            queue += [n.left, n.right]
    while out and out[-1] is None:
        out.pop()
    return out

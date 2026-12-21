import random
import sys

from solution import (Node, all_nodes, build, by_path, every_top_steps, every_top_steps_line, every_top_table, line,
                      max_path_best_from_zero, max_path_every_top, max_path_hand_up_both, max_path_no_clamp,
                      max_path_sum, raw_gain, size, trace_gain)

RUNGS = [max_path_every_top, max_path_sum]
EXAMPLE = [-6, 10, 8, 11, 12, None, -3]   # the short's tree


def brute(root):
    """Independent oracle: every pair of nodes (u, v), u == v allowed, fixes exactly one path. Sum each one."""
    parent, depth = {}, {}
    stack = [(root, None, 0)]
    nodes = []
    while stack:
        n, p, d = stack.pop()
        if n is None:
            continue
        nodes.append(n)
        parent[id(n)], depth[id(n)] = p, d
        stack.append((n.left, n, d + 1))
        stack.append((n.right, n, d + 1))
    best = None
    for i, u in enumerate(nodes):
        for v in nodes[i:]:
            a, b, total = u, v, 0
            while a is not b:                  # climb the deeper end until both ends meet at the top
                if depth[id(a)] >= depth[id(b)]:
                    total += a.val
                    a = parent[id(a)]
                else:
                    total += b.val
                    b = parent[id(b)]
            total += a.val                     # the top, counted once
            best = total if best is None else max(best, total)
    return best


def check(spec, want=None):
    root = build(spec)
    truth = brute(root)
    if want is not None:
        assert truth == want, (spec, truth)
    for rung in RUNGS:
        assert rung(root) == truth, (rung.__name__, spec)
    return truth


def test_official_examples():
    check([1, 2, 3], 6)
    check([-10, 9, 20, None, None, 15, 7], 42)


def test_our_example():
    assert check(EXAMPLE) == 33                      # eleven, ten, twelve
    t = by_path(build(EXAMPLE))
    assert t == {"": -6, "L": 10, "R": 8, "LL": 11, "LR": 12, "RR": -3}
    # the problem card: the long path through the top node, and the best one
    assert t["LR"] + t["L"] + t[""] + t["R"] == 24
    assert t["LL"] + t["L"] + t["LR"] == 33
    # the negative leaf only lowers eight
    assert t["R"] + t["RR"] == 5 and t["R"] == 8


def test_edge_cases():
    check([7], 7)                                    # one node
    check([-7], -7)                                  # one negative node: the answer is negative
    check([-8, -3, -5], -3)                          # all negative: the largest single node, not zero
    check([-3, -8, -5], -3)
    check([0], 0)
    check([1000], 1000)
    check([-1000], -1000)
    check([2, -1], 2)                                # drop a negative child
    check([-1, 2], 2)                                # drop a negative parent
    check([5, 4, None, 3, None, 2], 14)              # a line: the whole line
    check([5, -9, None, 3, None, 2], 5)              # a line cut by a big negative
    check([1, -2, 3], 4)                             # one side only
    check([0, 0, 0], 0)
    check([-1, -1, -1, -1, -1], -1)


def test_every_top_table():
    rows = every_top_table(build(EXAMPLE))
    assert rows == [("", 22, 8, 24), ("L", 11, 12, 33), ("LL", 0, 0, 11), ("LR", 0, 0, 12),
                    ("R", 0, 0, 8), ("RR", 0, 0, -3)]
    assert max(r[3] for r in rows) == 33


def test_walk_trace():
    best, ev = trace_gain(build(EXAMPLE))
    assert best == 33
    assert ev == [
        ("call", ""), ("call", "L"), ("call", "LL"),
        ("return", "LL", 0, 0, 11, 11, 11),
        ("call", "LR"),
        ("return", "LR", 0, 0, 12, 12, 12),
        ("return", "L", 11, 12, 33, 22, 33),
        ("call", "R"), ("call", "RR"),
        ("return", "RR", 0, 0, -3, -3, 33),
        ("return", "R", 0, 0, 8, 8, 33),
        ("return", "", 22, 8, 24, 16, 33),
    ]
    # minus three hands up minus three, and eight floors it at zero
    assert raw_gain(build(EXAMPLE))["RR"] == -3


def test_watch_out_tree():
    root = build([-8, -3, -5])
    assert max_path_sum(root) == -3
    assert max_path_best_from_zero(root) == 0
    best, ev = trace_gain(root)
    # the best starts at the root, minus eight, and minus three beats it
    assert [e[6] for e in ev if e[0] == "return"] == [-3, -3, -3]


def test_bugs_fail_on_the_cards():
    ex = build(EXAMPLE)
    assert max_path_hand_up_both(ex) == 35 != 33           # eleven, ten, twelve, minus six, eight: a fork
    assert max_path_no_clamp(build([4, -9, 3])) == 4 and max_path_sum(build([4, -9, 3])) == 7


def test_step_counts():
    ex = build(EXAMPLE)
    assert every_top_steps(ex) == 8                          # eleven, twelve, minus three twice; ten and eight once
    assert size(ex) == 6
    for n in (1, 2, 3, 10, 57):
        assert every_top_steps(line(n)) == every_top_steps_line(n)
    assert every_top_steps_line(30_000) == 449_985_000       # about four hundred fifty million
    assert 30_000 * 30_001 // 2 == 450_015_000               # pairs of ends, a node with itself included


def test_line_of_30000():
    sys.setrecursionlimit(100_000)
    root = line(30_000, 1)
    assert max_path_sum(root) == 30_000
    root = line(30_000, -1)
    assert max_path_sum(root) == -1


def test_all_nodes_order():
    assert [n.val for n in all_nodes(build(EXAMPLE))] == [-6, 10, 11, 12, 8, -3]


# ---------- random trees ----------

def random_tree(rng, n, lo, hi):
    if n == 0:
        return None
    left = rng.randint(0, n - 1)
    return Node(rng.randint(lo, hi), random_tree(rng, left, lo, hi), random_tree(rng, n - 1 - left, lo, hi))


def test_random_against_brute():
    rng = random.Random(124)
    negative_answers = 0
    for k in range(3000):
        n = rng.randint(1, 14)
        lo, hi = rng.choice([(-5, 5), (-9, 3), (-1000, 1000), (-6, -1), (0, 4)])
        root = random_tree(rng, n, lo, hi)
        want = brute(root)
        negative_answers += want < 0
        for rung in RUNGS:
            assert rung(root) == want, (rung.__name__, k)
        assert trace_gain(root)[0] == want
    assert negative_answers > 300


def test_bugs_are_really_wrong():
    rng = random.Random(9)
    wrong = {f.__name__: 0 for f in (max_path_best_from_zero, max_path_hand_up_both, max_path_no_clamp)}
    for _ in range(2000):
        root = random_tree(rng, rng.randint(1, 10), -6, 4)
        want = brute(root)
        for f in (max_path_best_from_zero, max_path_hand_up_both, max_path_no_clamp):
            wrong[f.__name__] += f(root) != want
    assert all(v > 0 for v in wrong.values()), wrong


def test_line_too_deep_for_default_limit():
    # in a fresh interpreter, at Python's default limit, the one-pass code cannot go thirty thousand deep
    import os
    import subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    code = ("import sys; from solution import line, max_path_sum\n"
            "try:\n    max_path_sum(line(30000))\n    print('ok')\nexcept RecursionError:\n    print('deep')\n")
    out = subprocess.run([sys.executable, "-c", code], cwd=here, capture_output=True, text=True).stdout.strip()
    assert out == "deep"

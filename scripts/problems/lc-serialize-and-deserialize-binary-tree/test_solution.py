import random
import sys

import pytest

from solution import (Node, build, deserialize, deserialize_levels, deserialize_spots, deserialize_stack,
                      from_paths, open_counts, serialize, serialize_levels, serialize_spots, serialize_stack,
                      shape, size, trace_read, trace_write)

RUNGS = [(serialize_spots, deserialize_spots), (serialize, deserialize),
         (serialize_stack, deserialize_stack), (serialize_levels, deserialize_levels)]

E = {"": 6, "L": 2, "R": 9, "LR": 4, "RR": 13}      # the example tree of the short
E_PRE = "6,2,#,4,#,#,9,#,13,#,#"


def round_trip(root):
    want = shape(root)
    for ser, de in RUNGS:
        s = ser(root)
        assert isinstance(s, str)
        assert shape(de(s)) == want, (ser.__name__, s)
        # a fresh decoder, from the string alone: no shared state
        assert shape(de(str(s))) == want


def test_official_examples():
    round_trip(build([1, 2, 3, None, None, 4, 5]))
    round_trip(build([]))
    assert serialize_levels(build([1, 2, 3, None, None, 4, 5])) == "1,2,3,#,#,4,5"   # LeetCode's own format
    assert serialize_levels(None) == ""


def test_our_example():
    root = from_paths(E)
    assert shape(root) == shape(build([6, 2, 9, None, 4, None, 13]))
    assert serialize(root) == E_PRE
    assert serialize_stack(root) == E_PRE
    assert serialize_spots(root) == "6,2,9,#,4,#,13"
    assert serialize_levels(root) == "6,2,9,#,4,#,13"
    round_trip(root)
    assert len(E_PRE.split(",")) == 2 * size(root) + 1


def test_edge_cases():
    round_trip(None)
    assert serialize(None) == "#"
    assert deserialize("#") is None
    assert deserialize_stack("#") is None
    assert serialize_spots(None) == "" and deserialize_spots("") is None
    round_trip(Node(-1000))
    round_trip(Node(1000))
    round_trip(Node(0))
    round_trip(build([-5, -5, -5]))                # repeats and negatives
    round_trip(build([1, 1, None, 1]))
    round_trip(build([12, 1, 3]))                  # the separator matters: 12 against 1 and 2
    assert serialize(build([12])) != serialize(build([1, 2]))


def test_numbers_alone_are_not_enough():
    # the think-first card: six with a left two, six with a right two
    a, b = build([6, 2]), build([6, None, 2])
    assert shape(a) != shape(b)
    vals = lambda s: [v for v in s.split(",") if v != "#"]
    assert vals(serialize(a)) == vals(serialize(b)) == ["6", "2"]
    assert serialize(a) == "6,2,#,#,#" and serialize(b) == "6,#,2,#,#"


def test_spots_example_and_cost():
    # spot k holds its children at 2k and 2k+1
    root = from_paths(E)
    assert serialize_spots(root) == "6,2,9,#,4,#,13"
    # a line of right children: node j sits in spot 2^j - 1
    for n in (1, 2, 3, 4, 5, 10, 20):
        line = from_paths({"R" * j: j for j in range(n)})
        s = serialize_spots(line)
        assert len(s.split(",")) == 2 ** n - 1
        assert len(serialize(line).split(",")) == 2 * n + 1
    assert 2 ** 20 - 1 == 1_048_575
    assert len(str(2 ** 10000 - 1)) == 3011         # the last spot for 10,000 nodes has 3,011 digits


def test_cost_numbers():
    # 10,000 nodes write 20,001 entries, 10,001 of them marks
    n = 10_000
    line = Node(0)
    cur = line
    for j in range(1, n):
        cur.right = Node(j % 2001 - 1000)
        cur = cur.right
    s = serialize_stack(line)
    parts = s.split(",")
    assert len(parts) == 2 * n + 1
    assert parts.count("#") == n + 1


def test_deep_line_breaks_recursion_but_not_the_stack():
    n = 10_000
    assert sys.getrecursionlimit() < n
    line = Node(1)
    cur = line
    for j in range(n - 1):
        cur.left = Node(-1000 + j % 2001)
        cur = cur.left
    with pytest.raises(RecursionError):
        serialize(line)
    s = serialize_stack(line)
    with pytest.raises(RecursionError):
        deserialize(s)
    back = deserialize_stack(s)
    assert shape(back) == shape(line)
    assert deserialize_levels(serialize_levels(line)) is not None
    assert shape(deserialize_levels(serialize_levels(line))) == shape(line)


def test_write_trace():
    ev = trace_write(from_paths(E))
    got = [e[2] if e[0] == "node" else "#" for e in ev]
    assert ",".join(map(str, got)) == E_PRE
    assert [e[1] for e in ev] == ["", "L", "LL", "LR", "LRL", "LRR", "R", "RL", "RR", "RRL", "RRR"]


def test_read_trace():
    root, ev = trace_read(E_PRE)
    assert shape(root) == shape(from_paths(E))
    want = [("call", "", 0), ("call", "L", 1), ("call", "LL", 2), ("return", "LL", 2),
            ("call", "LR", 3), ("call", "LRL", 4), ("return", "LRL", 4), ("call", "LRR", 5), ("return", "LRR", 5),
            ("return", "LR", 3), ("return", "L", 1),
            ("call", "R", 6), ("call", "RL", 7), ("return", "RL", 7), ("call", "RR", 8),
            ("call", "RRL", 9), ("return", "RRL", 9), ("call", "RRR", 10), ("return", "RRR", 10),
            ("return", "RR", 8), ("return", "R", 6), ("return", "", 0)]
    assert ev == want


def test_open_counts():
    # each number fills a spot and opens two, each mark fills one; the count ends at zero, never before
    assert open_counts(E_PRE) == [2, 3, 2, 3, 2, 1, 2, 1, 2, 1, 0]
    for _ in range(300):
        s = serialize(rand_tree(random.randint(0, 30)))
        c = open_counts(s)
        assert c[-1] == 0 and all(x > 0 for x in c[:-1])


def rand_tree(n, lo=-1000, hi=1000, skew=None):
    if n == 0:
        return None
    root = Node(random.randint(lo, hi))
    nodes = [root]
    free = [(root, "left"), (root, "right")]
    while len(nodes) < n:
        if skew:
            cands = [f for f in free if f[1] == skew] or free
            k = random.randrange(len(cands))
            parent, side = cands[k]
            free.remove(cands[k])
        else:
            k = random.randrange(len(free))
            parent, side = free.pop(k)
        child = Node(random.randint(lo, hi))
        setattr(parent, side, child)
        nodes.append(child)
        free += [(child, "left"), (child, "right")]
    return root


def height(node):
    best, stack = 0, [(node, 1)]
    while stack:
        n, d = stack.pop()
        if n:
            best = max(best, d)
            stack += [(n.left, d + 1), (n.right, d + 1)]
    return best


def test_random_round_trips():
    random.seed(297)
    for t in range(1500):
        n = random.randint(0, 40)
        lo, hi = random.choice([(-1000, 1000), (-3, 3), (0, 0), (995, 1000)])
        skew = random.choice([None, None, "left", "right"])
        root = rand_tree(n, lo, hi, skew)
        want = shape(root)
        rungs = RUNGS if height(root) <= 16 else RUNGS[1:]    # the spot list doubles per level
        strings = {}
        for ser, de in rungs:
            s = ser(root)
            strings[ser.__name__] = s
            assert shape(de(s)) == want, (t, ser.__name__, s)
        assert strings["serialize"] == strings["serialize_stack"]
        assert len(strings["serialize"].split(",")) == 2 * len(want) + 1


def test_random_level_specs():
    # trees built from random LeetCode style lists
    random.seed(7)
    for _ in range(500):
        spec = [random.randint(-1000, 1000)] + [random.choice([None, random.randint(-1000, 1000)]) for _ in range(random.randint(0, 25))]
        root = build(spec)
        round_trip(root) if height(root) <= 16 else None

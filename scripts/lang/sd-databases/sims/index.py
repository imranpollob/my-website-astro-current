"""A toy B-tree over one million rows: how many nodes does a lookup read, and how does a scan compare?

Toy model: every node holds 300 keys (a round number for the example, not a measured one).
The tree is bulk-loaded from sorted keys. Each lookup counts the nodes it visits.
"""
import math
import random
from bisect import bisect_left

ROWS = 1_000_000
FANOUT = 300
keys = list(range(ROWS))  # row ids 0 .. 999999, stored in id order in the table


def build(keys, fanout):
    """Leaves hold fanout keys each. Every branch level holds the largest key of each child."""
    level = [keys[i:i + fanout] for i in range(0, len(keys), fanout)]
    levels = [level]
    while len(level) > 1:
        tops = [node[-1] for node in level]
        level = [tops[i:i + fanout] for i in range(0, len(tops), fanout)]
        levels.append(level)
    return levels  # levels[0] = leaves ... levels[-1] = [root]


def lookup(levels, key):
    """Walk from the root to a leaf. Returns (found, nodes_read)."""
    idx, read = 0, 0
    for depth in range(len(levels) - 1, -1, -1):
        node = levels[depth][idx]
        read += 1
        pos = bisect_left(node, key)
        if depth == 0:
            return pos < len(node) and node[pos] == key, read
        if pos == len(node):
            return False, read
        idx = idx * FANOUT + pos


def scan(keys, key):
    """No index: read rows one by one until the id matches. Returns rows read."""
    for n, k in enumerate(keys, 1):
        if k == key:
            return n
    return len(keys)


levels = build(keys, FANOUT)
sizes = [len(lv) for lv in levels]
depth = len(levels)
print(f"rows {ROWS} fanout {FANOUT}")
print("nodes per level " + " ".join(str(n) for n in sizes))
print(f"levels {depth}")

rng = random.Random(7)
for key in rng.sample(range(ROWS), 2000):
    found, read = lookup(levels, key)
    assert found and read == depth, (key, read)
found, read = lookup(levels, ROWS + 5)
assert not found
print(f"index lookup reads {depth} nodes then 1 row = {depth + 1}")

# A scan reads up to every row. The last row costs the full table; a missing id also does.
assert scan(keys, ROWS - 1) == ROWS
assert scan(keys, -1) == ROWS
print(f"scan worst {ROWS}")

# The table a year ago, 10000 rows, and how depth grows with the table (computed from the fan-out).
def depth_for(n, fanout=FANOUT):
    d, nodes = 1, math.ceil(n / fanout)
    while nodes > 1:
        nodes = math.ceil(nodes / fanout)
        d += 1
    return d

assert depth_for(10_000) == 2 and depth_for(ROWS) == 3 and depth_for(100_000_000) == 4 and depth_for(1_000_000_000) == 4
print(f"depth for 10000 rows {depth_for(10_000)}, 1000000 rows {depth_for(ROWS)}, 100000000 rows {depth_for(100_000_000)}")
# The table grows 100 times, from a million to a hundred million rows: a scan reads 100 times more, a lookup one more step.
assert 100_000_000 // ROWS == 100 and depth_for(ROWS) + 1 == 4 and depth_for(100_000_000) + 1 == 5
print(f"scan growth {100_000_000 // ROWS} times, index reads {depth_for(ROWS) + 1} to {depth_for(100_000_000) + 1}")

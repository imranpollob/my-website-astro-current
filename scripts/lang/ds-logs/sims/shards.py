"""Split the exchange's own log into shards by address: order holds per shard, not across."""
from _log import MAIN, shard, split, changes as changes_of

SHARDS = 4
changes = changes_of(MAIN)


lanes = split(changes, SHARDS)
for i, lane in enumerate(lanes):
    print("shard", i, *(f"{a}{d:+d}@{h}" for h, a, d in lane))
assert [shard(n, SHARDS) for n in ("Bob", "Alice", "cafe", "taxi")] == [0, 1, 2, 3]


def read(lanes, turns):
    """A reader takes the next entry from the shard named by each turn."""
    pos, seen = [0] * len(lanes), []
    for i in turns:
        seen.append(lanes[i][pos[i]])
        pos[i] += 1
    return seen


# Bob's shard is read faster than Alice's: Bob's first coins show before Alice loses them.
bob, alice = shard("Bob", SHARDS), shard("Alice", SHARDS)
turns = [alice, bob, bob, alice]
seen = read(lanes, turns)
print("read", *(f"{a}{d:+d}@{h}" for h, a, d in seen))
plus = seen.index((1, "Bob", 3))
minus = [c for c in seen if c == (1, "Alice", -3)]
assert seen[:3] == [(0, "Alice", 10), (1, "Bob", 3), (2, "Bob", -1)]
assert seen[3] == (1, "Alice", -3)
assert seen.index((1, "Alice", -3)) > plus and minus


def per_address_in_order(seen):
    last = {}
    for h, a, _ in seen:
        if h < last.get(a, -1):
            return False
        last[a] = h
    return True


# Whatever the speeds, one reader per shard sees each address in order; the whole history is not.
import random

rng = random.Random(7)
disordered = 0
for _ in range(1000):
    turns = [i for i, lane in enumerate(lanes) for _ in lane]
    rng.shuffle(turns)
    s = read(lanes, turns)
    assert per_address_in_order(s)
    disordered += [h for h, _, _ in s] != sorted(h for h, _, _ in s)
assert disordered > 900
print("runs with per address order 1000, runs out of chain order", disordered)

# Growing from four shards to five moves most keys.
keys = [f"address-{i}" for i in range(1000)]
moved = sum(shard(k, 4) != shard(k, 5) for k in keys)
print("moved", moved, "of 1000")
assert 750 <= moved <= 850
assert shard("Bob", 4) != shard("Bob", 5)
print("Bob", shard("Bob", 4), "to", shard("Bob", 5))

# And a moved key can be read out of order: old changes wait in a long shard, new ones do not.
old_lane, new_lane = shard("Bob", 4), shard("Bob", 5)
log = [[] for _ in range(5)]
log[old_lane] = [("filler", 0)] * 3 + [("Bob", "old")]
log[new_lane] = [("Bob", "new")]
order, pos = [], [0] * 5
while any(pos[i] < len(log[i]) for i in range(5)):
    for i in range(5):  # one entry from each shard in turn
        if pos[i] < len(log[i]):
            order.append(log[i][pos[i]])
            pos[i] += 1
assert order.index(("Bob", "new")) < order.index(("Bob", "old"))
print("after growing: Bob's new change read before the old one")

# A consumer group: each shard goes to exactly one reader, and a survivor resumes from saved offsets.
assign = {"A": [0, 1], "B": [2, 3]}
assert sorted(s for v in assign.values() for s in v) == list(range(SHARDS))
saved, done = [0] * SHARDS, []


def work(reader, limit):
    for s in assign[reader]:
        for c in lanes[s][saved[s] : limit]:
            done.append(c)
            saved[s] += 1  # saved in the same transaction as the reader's output


work("A", 2)
work("B", 0)  # B dies before it finishes anything more
assign = {"A": [0, 1, 2, 3]}
work("A", len(changes))
assert sorted(done) == sorted(changes)  # nothing lost, nothing twice
print("group: survivor takes all four shards, every change processed once")

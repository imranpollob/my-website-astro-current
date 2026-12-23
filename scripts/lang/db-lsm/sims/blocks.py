"""The node card: four toy blocks of 1,000 changes, gathered into one sorted file."""
import random

from _lsm import LSM

rng = random.Random(7)
BLOCKS, PER_BLOCK, ACCOUNTS, HOT, HOT_SHARE = 4, 1000, 1_000_000, 50, 0.3
db = LSM(capacity=10**9)  # flushed by hand after the fourth block
hot = rng.sample(range(ACCOUNTS), HOT)
last, times = {}, {}
for block in range(1, BLOCKS + 1):
    for i in range(PER_BLOCK):
        key = rng.choice(hot) if rng.random() < HOT_SHARE else rng.randrange(ACCOUNTS)
        db.put(key, (block, i))
        last[key] = (block, i)
        times[key] = times.get(key, 0) + 1
    assert not db.files
db.flush()
f = db.files[0]
keys = [k for k, _ in f]
assert len(db.files) == 1 and keys == sorted(keys) and dict(f) == last
assert len(f) < BLOCKS * PER_BLOCK
print("blocks", BLOCKS)
print("changes per block", PER_BLOCK)
print("changes", BLOCKS * PER_BLOCK)
print("entries in the file", len(f))
print("files written", len(db.files))
busiest = max(times, key=lambda k: (times[k], -k))
assert sum(1 for k, _ in f if k == busiest) == 1 and dict(f)[busiest] == last[busiest]
print("busiest account changed", times[busiest])

# Three toy keys for the block card: they arrive in no order, and the memtable sorts them.
arrive = [f"{k:02x}" for k in random.Random(3).sample(range(256), 3)]
mem = LSM(capacity=10)
for k in arrive:
    mem.put(k, 1)
assert [k for k, _ in mem.log] == arrive and sorted(mem.mem) != arrive
print("toy keys arrive", " ".join(arrive))

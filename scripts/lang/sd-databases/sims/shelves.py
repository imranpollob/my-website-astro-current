"""Key-value, wide-column and time-series toys: what each shape makes cheap, and what it does not. Toy numbers."""
import hashlib
import random

# --- key-value: a lookup by key is one step; a question about the values is a scan
N = 100_000
sessions = {f"s{i}": ("berlin" if i % 10 == 0 else "paris") for i in range(N)}
assert sessions["s4242"] == "paris"
print(f"key-value lookup reads 1 of {N}")
hits = [k for k, city in sessions.items() if city == "berlin"]      # touches every value
assert len(hits) == N // 10
print(f"key-value 'all sessions from berlin' reads {len(sessions)}")

# --- wide-column: rows sorted by key and cut into ranges, one server per range
WRITES = 100_000
SERVERS = 4
rng = random.Random(7)


def spread_key(i):
    return hashlib.md5(f"user{rng.randrange(10_000)}".encode()).hexdigest()   # high-cardinality, spread


def server_for_hex(key):
    return min(int(key[0], 16) * SERVERS // 16, SERVERS - 1)


spread = [0] * SERVERS
for i in range(WRITES):
    spread[server_for_hex(spread_key(i))] += 1
assert max(spread) - min(spread) < WRITES * 0.02 and sum(spread) == WRITES
print("spread keys writes per server " + " ".join(str(n) for n in spread))

# a key that starts with the time: every new write sorts after all the old ones, so it lands in the last range
from bisect import bisect_right

cuts = [25_000, 50_000, 75_000]                                          # range boundaries over the keys written so far
timed = [0] * SERVERS
for t in range(75_000, 75_000 + WRITES):                                 # new timestamps are always larger than old keys
    timed[bisect_right(cuts, t)] += 1
assert timed == [0, 0, 0, WRITES]
print("timestamp-first keys writes per server " + " ".join(str(n) for n in timed))

# --- time-series: chunks by day, a range query touches few, old data leaves a whole chunk at a time
PER_DAY = 86_400                                                         # one tick a second
DAYS = 10
chunks = {d: PER_DAY for d in range(DAYS)}
last_hour_chunks = {(DAYS * PER_DAY - 3600) // PER_DAY, (DAYS * PER_DAY - 1) // PER_DAY}
assert last_hour_chunks == {9}
print(f"time-series last hour touches {len(last_hour_chunks)} of {DAYS} chunks")
RETAIN = 7
for old in [d for d in chunks if d < DAYS - RETAIN]:
    del chunks[old]
assert len(chunks) == RETAIN
print(f"time-series keep {RETAIN} days: dropped {DAYS - RETAIN} chunks, not {(DAYS - RETAIN) * PER_DAY} rows one by one")

# --- which shelf: a workload is described by what it needs
SHELVES = {
    "relational": lambda w: w["must_agree"] or w["joins"],
    "key-value": lambda w: w["by_key"] and not w["must_agree"],
    "wide-column": lambda w: w["firehose"],
    "time-series": lambda w: w["by_time"],
}
ORDER = ["time-series", "wide-column", "relational", "key-value"]
WORK = {
    "balances": dict(must_agree=True, joins=True, by_key=False, firehose=False, by_time=False),
    "sessions": dict(must_agree=False, joins=False, by_key=True, firehose=False, by_time=False),
    "price ticks": dict(must_agree=False, joins=False, by_key=False, firehose=False, by_time=True),
    "event firehose": dict(must_agree=False, joins=False, by_key=False, firehose=True, by_time=False),
}
for name, w in WORK.items():
    shelf = next(s for s in ORDER if SHELVES[s](w))
    print(f"{name} -> {shelf}")
assert [next(s for s in ORDER if SHELVES[s](w)) for w in WORK.values()] == ["relational", "key-value", "time-series", "wide-column"]

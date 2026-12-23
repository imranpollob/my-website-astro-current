"""Read replicas and shards in a toy model. Request rates are made up for the example."""
import hashlib
import random

# --- replicas: reads spread out, but every copy replays every write
READS, WRITES, REPLICAS = 900, 100, 3
per_replica_reads = READS // REPLICAS
assert per_replica_reads == 300
print(f"one server: reads {READS} writes {WRITES}")
print(f"primary plus {REPLICAS} replicas: each replica reads {per_replica_reads} and replays {WRITES} writes; primary writes {WRITES}")

# a replica follows the primary a little behind
primary, replica = {"alice": 100}, {"alice": 100}
log = []
def write(key, value):
    primary[key] = value
    log.append((key, value))
write("alice", 70)                                   # tick 0
stale_read = replica["alice"]                        # tick 1: the change has not arrived yet
for key, value in log:                               # tick 2: the replica replays it
    replica[key] = value
fresh_read = replica["alice"]
assert (stale_read, fresh_read) == (100, 70)
print(f"replica read after write: before replay {stale_read} after replay {fresh_read}")

# --- shards: split the keys, so each shard takes a share of the writes
SHARDS = 4
def shard_of(user):
    return int(hashlib.md5(user.encode()).hexdigest(), 16) % SHARDS

rng = random.Random(7)
users = [f"user{i}" for i in range(10_000)]
counts = [0] * SHARDS
for _ in range(100_000):
    counts[shard_of(rng.choice(users))] += 1
assert all(24_000 < c < 26_000 for c in counts) and sum(counts) == 100_000
print("writes per shard " + " ".join(str(c) for c in counts))
print(f"writes per second per shard {WRITES // SHARDS} of {WRITES}")

# a transfer between two random users: one shard or two?
cross = 0
TRANSFERS = 10_000
for _ in range(TRANSFERS):
    a, b = rng.sample(users, 2)
    cross += shard_of(a) != shard_of(b)
share = cross * 100 // TRANSFERS
assert 73 <= share <= 77
print(f"transfers touching two shards {cross} of {TRANSFERS} ({share} percent)")
print(f"share from the formula {100 - 100 // SHARDS} percent")

# --- do the estimate before you shard
USERS, ACTIONS = 10_000, 20
per_second = USERS * ACTIONS / 86_400
assert round(per_second, 1) == 2.3
print(f"writes per second {per_second:.1f} for {USERS} users at {ACTIONS} writes a day")

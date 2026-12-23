"""A toy mempool that holds six transactions, plus Geth's default pool size.

Fees are units, not money. When the pool is full, a newcomer must beat the cheapest
one, which is then dropped. A block takes the three highest fees.
"""
CAP, BLOCK = 6, 3


def add(pool, name, fee):
    if len(pool) < CAP:
        pool[name] = fee
        return "added"
    low = min(pool, key=lambda k: (pool[k], k))
    if fee <= pool[low]:
        return "refused"
    del pool[low]
    pool[name] = fee
    return f"added, {low} dropped"


START = [("a", 9), ("b", 7), ("c", 6), ("d", 5), ("e", 4), ("f", 3)]
pool = {}
for n, f in START:
    add(pool, n, f)
assert len(pool) == CAP
print("full pool:", " ".join(f"{n}:{f}" for n, f in sorted(pool.items(), key=lambda kv: -kv[1])))

print(f"room for {CAP}, a block takes {BLOCK}")
for n, f in (("g", 8), ("h", 2)):
    print(f"new {n} offering {f}: {add(pool, n, f)}")
assert "f" not in pool and "g" in pool and "h" not in pool
assert sorted(pool.values(), reverse=True) == [9, 8, 7, 6, 5, 4]

block = sorted(pool, key=lambda k: -pool[k])[:BLOCK]
print("next block takes:", " ".join(f"{k}:{pool[k]}" for k in block))
assert [pool[k] for k in block] == [9, 8, 7]

# Geth's defaults, read from core/txpool/legacypool/legacypool.go at the time of writing
GLOBAL_SLOTS, GLOBAL_QUEUE = 4096 + 1024, 1024
assert GLOBAL_SLOTS + GLOBAL_QUEUE == 6144
print(f"Geth default: {GLOBAL_SLOTS} + {GLOBAL_QUEUE} = {GLOBAL_SLOTS + GLOBAL_QUEUE} slots")

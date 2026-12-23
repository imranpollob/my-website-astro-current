"""Alice has ten coins. A cached balance approves two withdrawals of ten. Toy model."""
db = {"balance": 10}
cache = {"balance": 10}               # copied when the key was cached, ttl not yet reached
approved = []
for n in (1, 2):                      # two withdrawals of ten, a second apart
    if cache["balance"] >= 10:        # the check reads the cache
        approved.append(10)
        db["balance"] -= 10           # the ledger moves; nothing tells the cache
print(f"cached check approved {len(approved)} withdrawals, total out {sum(approved)}, ledger balance {db['balance']}")
assert len(approved) == 2 and sum(approved) == 20 and db["balance"] == -10
# the safe way: check and subtract in one step at the source of truth
db = {"balance": 10}
approved = []
for n in (1, 2):
    if db["balance"] >= 10:
        db["balance"] -= 10
        approved.append(10)
print(f"source check approved {len(approved)} withdrawal, total out {sum(approved)}, ledger balance {db['balance']}")
assert len(approved) == 1 and db["balance"] == 0

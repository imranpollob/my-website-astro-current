"""Which key names a deposit? A toy chain: each log knows its transaction and its two positions.

"block index" counts logs across the whole block, which is what Ethereum's logIndex field means.
"tx place" counts logs inside one transaction. Hashes are made-up labels.
"""


def block(*txs):
    """txs: (hash, [coins to Alice, ...]) in block order; other users' logs are coins 0."""
    logs = []
    for tx_hash, amounts in txs:
        for place, coins in enumerate(amounts):
            logs.append({"tx": tx_hash, "block index": len(logs), "tx place": place, "coins": coins})
    return logs


def credit(deliveries, key):
    stamps, balance = set(), 0
    for log in deliveries:
        if log["coins"] and key(log) not in stamps:
            stamps.add(key(log))
            balance += log["coins"]
    return balance


KEYS = {
    "hash only": lambda g: g["tx"],
    "hash and block index": lambda g: (g["tx"], g["block index"]),
    "hash and tx place": lambda g: (g["tx"], g["tx place"]),
}

# one transaction that sends Alice two transfers
two = block(("A", [5, 3]))
for name, key in KEYS.items():
    print(f"two transfers in one transaction, {name}: balance {credit(two, key)} of 8")
assert [credit(two, k) for k in KEYS.values()] == [5, 8, 8]

# the same transaction read again after a reorg moved it into another block
old = block(("B", [0, 0, 0]), ("C", [0, 0, 0, 0]), ("A", [5]))
new = block(("D", [0, 0]), ("A", [5]))
a_old, a_new = [g for g in old if g["tx"] == "A"][0], [g for g in new if g["tx"] == "A"][0]
print(f"old block: block index {a_old['block index']} tx place {a_old['tx place']}")
print(f"new block: block index {a_new['block index']} tx place {a_new['tx place']}")
for name, key in KEYS.items():
    print(f"moved by a reorg, {name}: balance {credit([a_old, a_new], key)} of 5")
assert [credit([a_old, a_new], k) for k in KEYS.values()] == [5, 10, 5]

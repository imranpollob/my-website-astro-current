"""The checks before a credit, on toy data: the receipt, the token's address, the real balance change,
inner calls in a trace, the key of a log, and a sweep that leaves the ledger alone."""

DEPOSIT = "deposit-1"

# 1. A failed transaction is in a block and still shows the amount it meant to send.
txs = [dict(to=DEPOSIT, value=2, status=1), dict(to=DEPOSIT, value=3, status=0)]
naive = sum(t["value"] for t in txs if t["to"] == DEPOSIT)
right = sum(t["value"] for t in txs if t["to"] == DEPOSIT and t["status"] == 1)
assert naive == 5 and right == 2
print("receipt amounts " + " ".join(str(t["value"]) for t in txs))
print(f"receipt naive {naive} right {right}")

# 2. Two contracts can use one symbol. Only the address tells them apart. Toy addresses.
tokens = {"0xAAA1": "USDX", "0xBAD9": "USDX"}
ALLOWED = {"0xAAA1"}
assert tokens["0xAAA1"] == tokens["0xBAD9"]
for address, symbol in tokens.items():
    print(f"token {address} symbol {symbol} {'accepted' if address in ALLOWED else 'rejected'}")


# 3. A toy token that keeps a fee, so the event amount is not what arrived.
def transfer(balances, sender, to, amount, fee):
    balances[sender] -= amount
    balances[to] += amount - fee
    balances["token"] += fee
    return dict(event_amount=amount)


balances = {"alice": 100, DEPOSIT: 10, "token": 0}
before = balances[DEPOSIT]
event = transfer(balances, "alice", DEPOSIT, 100, 2)
arrived = balances[DEPOSIT] - before
assert event["event_amount"] == 100 and arrived == 98
print(f"fee event {event['event_amount']} before {before} after {balances[DEPOSIT]} arrived {arrived}")

# 4. Inner calls. A frame with an error undoes everything inside it.
trace = dict(to="shop-contract", value=0, calls=[
    dict(to=DEPOSIT, value=4, calls=[]),
    dict(to="helper", value=0, error="execution reverted", calls=[dict(to=DEPOSIT, value=6, calls=[])]),
])


def paid(frame, address):
    if frame.get("error"):
        return 0
    return (frame["value"] if frame["to"] == address else 0) + sum(paid(c, address) for c in frame["calls"])


def every_frame(frame, address):
    """A careless walker: it counts frames without looking for errors."""
    return (frame["value"] if frame["to"] == address else 0) + sum(every_frame(c, address) for c in frame["calls"])


top_level = trace["value"] if trace["to"] == DEPOSIT else 0
careless = every_frame(trace, DEPOSIT)
undone = careless - paid(trace, DEPOSIT)
assert top_level == 0 and paid(trace, DEPOSIT) == 4 and undone == 6 and careless == 10
print(f"trace top-level {top_level} real {paid(trace, DEPOSIT)} undone {undone} careless {careless}")


# 5. A log's index counts its place in the whole block, so it can change when mined again.
def block_index(block, txid, nth):
    i = 0
    for tx, logs in block:
        if tx == txid:
            return i + nth
        i += logs
    raise KeyError(txid)


first = [("other", 2), ("mine", 1)]
again = [("x", 4), ("y", 3), ("mine", 1)]
a, b = block_index(first, "mine", 0), block_index(again, "mine", 0)
assert (a, b) == (2, 7)
assert len({("mine", a), ("mine", b)}) == 2 and len({("mine", 0), ("mine", 0)}) == 1
print(f"log block index first {a} again {b} inside tx 0")

# 6. A sweep moves coins between the exchange's own wallets. Customer balances do not change.
ledger = {"Alice": 5}
wallets = {"deposit": 5, "hot": 0, "cold": 0}
total = sum(wallets.values())
keep_hot = 1
wallets = {"deposit": 0, "hot": keep_hot, "cold": wallets["deposit"] - keep_hot}
assert ledger == {"Alice": 5} and sum(wallets.values()) == total
print(f"sweep cold {wallets['cold']} hot {wallets['hot']} ledger {ledger['Alice']}")

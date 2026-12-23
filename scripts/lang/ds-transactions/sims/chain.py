"""Toy chain rules. Ethereum style: a block's transactions run one at a time, and a revert undoes all of one.
Solana style: each transaction lists the accounts it writes, and those that do not overlap run together."""
AMOUNT = 4


class Revert(Exception):
    pass


def withdraw(state, who, amount):
    if state["deposit"][who] < amount:
        raise Revert("not enough")
    state["deposit"][who] -= amount
    state["wallet"][who] += amount


state = {"deposit": {"alice": 5}, "wallet": {"alice": 0}, "nonce": 0}
results = []
for tx in ("first", "second"):
    before = {k: dict(state[k]) for k in ("deposit", "wallet")}
    state["nonce"] += 1                  # the nonce moves on even when the call reverts
    try:
        withdraw(state, "alice", AMOUNT)
        results.append("success")
    except Revert:
        state.update(before)
        results.append("reverted")
    print(tx, results[-1], "deposit", state["deposit"]["alice"], "wallet", state["wallet"]["alice"])
assert results == ["success", "reverted"] and state["deposit"]["alice"] == 1 and state["wallet"]["alice"] == 4
assert state["nonce"] == 2


def rounds(txs):
    """Greedy: each round takes every waiting transaction whose written accounts are all free."""
    waiting, out = list(txs), []
    while waiting:
        locked, now = set(), []
        for name, writes in waiting:
            if not locked & writes:
                locked |= writes
                now.append(name)
        out.append(now)
        waiting = [(n, w) for n, w in waiting if n not in now]
    return out


plan = rounds([("withdraw 1", {"alice"}), ("withdraw 2", {"alice"}), ("Bob pays Carol", {"bob", "carol"})])
print("rounds:", plan)
assert plan == [["withdraw 1", "Bob pays Carol"], ["withdraw 2"]]

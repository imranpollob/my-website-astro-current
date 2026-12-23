"""Two things a plain get-and-set store cannot promise, and a database update with a rule and a transaction can: a balance that two requests both approve,
and a transfer cut in half. Toy model with fixed interleavings."""

# 1. Alice has 100. Two requests each withdraw 80 at the same time.
def two_withdrawals_no_transaction():
    store = {"alice": 100}
    out = []
    # both requests read first
    r1 = store["alice"]
    r2 = store["alice"]
    for name, seen in (("first", r1), ("second", r2)):
        if seen >= 80:
            out.append(name)
    # then each writes what it computed from what it read
    store["alice"] = r1 - 80
    store["alice"] = r2 - 80
    return store["alice"], len(out) * 80


def two_withdrawals_in_update():
    """UPDATE accounts SET balance = balance - 80, with a rule that balance may not go below zero.
    The second update waits for the first, then starts from the new row (PostgreSQL docs, Read Committed)."""
    store = {"alice": 100}
    paid, refused = 0, 0
    for _ in range(2):
        new = store["alice"] - 80
        if new < 0:
            refused += 1
            continue
        store["alice"] = new
        paid += 80
    return store["alice"], paid, refused


bal, paid = two_withdrawals_no_transaction()
assert (bal, paid) == (20, 160)
print(f"no transaction: balance {bal} paid out {paid} started with 100")
bal, paid, refused = two_withdrawals_in_update()
assert (bal, paid, refused) == (20, 80, 1)
print(f"update with a rule: balance {bal} paid out {paid} refused {refused}")

# 2. Transfer 30 from Alice to Bob; the server dies between the two writes.
def transfer(store, crash_between, transactional):
    snapshot = dict(store)
    try:
        store["alice"] -= 30
        if crash_between:
            raise RuntimeError("server died")
        store["bob"] += 30
    except RuntimeError:
        if transactional:
            store.clear()
            store.update(snapshot)             # roll back: as if it never started
    return store


a = transfer({"alice": 100, "bob": 50}, True, False)
b = transfer({"alice": 100, "bob": 50}, True, True)
assert a == {"alice": 70, "bob": 50} and sum(a.values()) == 120
assert b == {"alice": 100, "bob": 50} and sum(b.values()) == 150
print(f"crash without transaction: alice {a['alice']} bob {a['bob']} total {sum(a.values())}")
print(f"crash with transaction: alice {b['alice']} bob {b['bob']} total {sum(b.values())}")

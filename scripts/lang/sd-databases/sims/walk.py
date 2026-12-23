"""Alice taps Pay: a session lookup in a key-value store, then a transaction in a relational store. Toy data."""
sessions = {"s-91f2": "alice"}                  # key-value: one key, one answer
accounts = {"alice": 100, "bob": 50}            # relational: balances, with a rule that a balance may not go below zero


class RuleBroken(Exception):
    pass


def pay(sender, receiver, amount):
    snapshot = dict(accounts)
    try:
        accounts[sender] -= amount
        if accounts[sender] < 0:
            raise RuleBroken("balance below zero")
        accounts[receiver] += amount
    except RuleBroken:
        accounts.clear()
        accounts.update(snapshot)
        return False
    return True


who = sessions["s-91f2"]
assert who == "alice"
print(f"session s-91f2 is {who}")
ok = pay(who, "bob", 30)
assert ok and accounts == {"alice": 70, "bob": 80}
print(f"pay 30 ok alice {accounts['alice']} bob {accounts['bob']}")
ok = pay(who, "bob", 90)
assert not ok and accounts == {"alice": 70, "bob": 80}
print(f"pay 90 refused alice {accounts['alice']} bob {accounts['bob']}")

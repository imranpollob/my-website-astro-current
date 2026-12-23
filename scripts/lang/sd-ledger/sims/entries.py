"""Double entry: a balance is a sum of lines, every transaction sums to zero, and so does the whole ledger."""
from _ledger import Ledger, Refused

led = Ledger()
led.post([("bank", -100), ("alice", 100)])      # Alice's money arrives from outside
led.post([("bank", -50), ("bob", 50)])
pay = led.post([("alice", -5), ("bob", 5)])     # Alice pays Bob
led.post([("bob", -20), ("alice", 20)])         # Bob pays Alice
alice = [amount for _, account, amount in led.entries if account == "alice"]
assert alice == [100, -5, 20] and sum(alice) == 115
print("alice lines " + " ".join(f"{a:+d}" for a in alice) + f" sum {sum(alice)}")
lines = [(account, amount) for txn, account, amount in led.entries if txn == pay]
assert lines == [("alice", -5), ("bob", 5)] and sum(a for _, a in lines) == 0
print("pay " + " ".join(f"{who} {a:+d}" for who, a in lines) + f" sum {sum(a for _, a in lines)}")

led = Ledger()
led.post([("bank", -100), ("alice", 100)])
led.post([("bank", -50), ("bob", 50)])
led.post([("alice", -5), ("bob", 5)])
bal = led.rebuild()
assert bal == {"bank": -150, "alice": 95, "bob": 55} and sum(bal.values()) == 0
print(f"whole bank {bal['bank']} alice {bal['alice']} bob {bal['bob']} total {sum(bal.values())}")
for txn in (1, 2):                              # the two deposits, as the bank's account and the user's see them
    print("deposit " + " ".join(f"{who} {a:+d}" for t, who, a in led.entries if t == txn))

before = list(led.entries)
try:
    led.post([("bob", 5)])                      # a line with no partner
    raise AssertionError("should refuse")
except Refused:
    assert led.entries == before
    print("lone line bob +5 refused")

"""The ledger keeps the key with the transaction, so a retried posting is recorded once."""
from _ledger import Ledger, Refused

led = Ledger()
led.post([("bank", -100), ("alice", 100)])
lines = [("alice", -5), ("bob", 5)]
first = led.post(lines, key="pay-7f3a")
again = led.post(lines, key="pay-7f3a")          # the reply was lost, so the app sent it again
assert first == again and len(led.entries) == 4 and led.cached["alice"] == 95
print(f"key pay-7f3a txn {first} retry txn {again}")
print(f"alice {led.cached['alice']} lines for the payment 2")
try:
    led.post([("alice", -50), ("bob", 50)], key="pay-7f3a")
    raise AssertionError("should refuse")
except Refused:
    print("same key other amount refused")

blind = Ledger()
blind.post([("bank", -100), ("alice", 100)])
blind.post(lines)
blind.post(lines)
assert blind.cached["alice"] == 90
print(f"without a key alice {blind.cached['alice']}")

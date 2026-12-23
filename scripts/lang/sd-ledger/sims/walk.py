"""Alice cashes out 30: key, check and hold, send, post, retry, then compare with the bank."""
from _ledger import Ledger

led = Ledger()
led.post([("bank", -100), ("alice", 100)])
lines = [("alice", -30), ("bank", 30)]
assert led.available("alice") >= 30
txn = led.post(lines, key="out-91c2", hold=True)
print(f"hold txn posted {led.cached['alice']} available {led.available('alice')}")
led.finish(txn, "posted")                                   # the bank confirms it sent the money
print(f"confirmed posted {led.cached['alice']} available {led.available('alice')}")
assert led.post(lines, key="out-91c2", hold=True) == txn and len(led.entries) == 4
print("retry same key saved transaction")
assert sum(led.cached.values()) == 0
sent = -30                                                  # the bank statement line, from the bank's side
ours = -sum(a for t, acc, a in led.entries if t == txn and acc == "bank")
assert sent == ours
print(f"total {sum(led.cached.values())} statement {sent} ledger {ours} match")

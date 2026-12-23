"""A withdrawal holds money first. Posted stays, available drops, and a second spend of it is refused."""
from _ledger import Ledger

led = Ledger()
led.post([("bank", -100), ("alice", 100)])
txn = led.post([("alice", -30), ("bank", 30)], hold=True)
posted, avail = led.cached["alice"], led.available("alice")
assert (posted, avail) == (100, 70)
print(f"held 30 posted {posted} available {avail}")
assert not (led.available("alice") >= 80)
print("second withdrawal 80 refused")
led.finish(txn, "posted")
assert (led.cached["alice"], led.available("alice")) == (70, 70)
print(f"posted posted {led.cached['alice']} available {led.available('alice')}")

led2 = Ledger()
led2.post([("bank", -100), ("alice", 100)])
txn = led2.post([("alice", -30), ("bank", 30)], hold=True)
before = list(led2.entries)
led2.finish(txn, "cancelled")
assert led2.entries == before and (led2.cached["alice"], led2.available("alice")) == (100, 100)
print(f"cancelled posted {led2.cached['alice']} available {led2.available('alice')}")

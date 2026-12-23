"""The replay card's small case: Alice (account 0) and Bob (account 1), two transfers that
reached the log, one that did not, and pages on disk that were never written."""
from _store import Store

ALICE, BOB = 0, 1
s = Store(2)
s.transfer(ALICE, BOB, 30)
s.flush()
s.transfer(BOB, ALICE, 10)
s.flush()
s.transfer(ALICE, BOB, 5)                    # still in memory when the power fails
start = s.pages[0][1]
print(f"disk pages before replay: alice {start[ALICE]} bob {start[BOB]}")
for lsn, new in s.log:
    print(f"log {lsn}: alice {dict(new)[ALICE]} bob {dict(new)[BOB]}")
(lost_lsn, lost), = s.tail
print(f"never flushed: alice {dict(lost)[ALICE]} bob {dict(lost)[BOB]}")
assert s.recover() == 2
print(f"after replay: alice {s.balance(ALICE)} bob {s.balance(BOB)}")
assert (s.balance(ALICE), s.balance(BOB)) == (80, 120)

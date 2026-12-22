"""Sealing a bid between 1 and 100: a bare hash leaks it, a random secret hides it."""
from _hashing import *

fp = plain_commit(BID)
found, tries = guess_bid(fp)
assert found == BID and tries <= 100
sealed = salted_commit(BID)
assert guess_bid(sealed) == (None, 100)
assert salted_commit(BID) == sealed                # the reveal matches
assert salted_commit(37) != sealed                 # another bid does not
assert len(SECRET) == 32
print("bare hash of the bid:", fp[:16])
print(f"Mallory finds bid {found} after {tries} tries")
print("sealed with a secret:", sealed[:16])
print("Mallory tries 100 bids without the secret: no match")

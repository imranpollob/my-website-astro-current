"""Toy: the limit lives in the program inside the box."""
from _box import (ALICE_COINS, APPROVED, BUGGY, EDITED, FIRST_COINS, LIMIT, MALLORY_COINS,
                  Box, check_signature, pack)

box = Box(APPROVED)
ok = [("alice", ALICE_COINS)]
big = [("mallory", MALLORY_COINS)]
assert check_signature(box.public, pack(ok), box.sign(ok))
assert box.sign(big) is None
print(f"limit {LIMIT}: alice {ALICE_COINS} signed, mallory {MALLORY_COINS} refused")

# Mallory starts a copy with the check cut out: same answers from outside, no limit.
copy = Box(EDITED)
assert copy.public == box.public and copy.sign(ok) == box.sign(ok)
assert copy.sign(big) is not None
print(f"edited copy: alice {ALICE_COINS} signed, mallory {MALLORY_COINS} signed")

# The approved program has a bug: it checks only the first payment.
two = [("mallory", FIRST_COINS), ("mallory", MALLORY_COINS)]
assert Box(BUGGY).sign(two) is not None
assert Box(APPROVED).sign(two) is None
print(f"buggy program: request of {FIRST_COINS} then {MALLORY_COINS} coins signed; correct program refuses it")

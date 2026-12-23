"""A committee bridge (toy: a signature is just the signer's name), and what a forged lock does to it."""
from _bridge import Bridge

SIGNERS = ["S1", "S2", "S3", "S4", "S5"]
NEED = 3


def accepted(signed_by):
    """The far chain counts signatures. It cannot see whether the lock really happened."""
    return len(set(signed_by) & set(SIGNERS)) >= NEED


print(f"signers {len(SIGNERS)} need {NEED}")
assert not accepted(["S1", "S2"]) and accepted(["S1", "S2", "S3"])
assert not accepted(["S1", "S1", "S1"])  # one signer cannot count three times
print("two_signatures refused")
print("three_signatures accepted")

# the honest state after the walk: ledger.py
b = Bridge()
b.lock(5)
b.mint(1, "Alice", 5)
b.lock(3)
b.mint(2, "Carol", 3)
b.pay("Alice", "Bob", 2)
b.burn("Bob", 2)
assert b.vault == b.supply() == 6
print(f"before vault {b.vault} supply {b.supply()}")

# Mallory holds three keys and signs a lock that never happened.
assert accepted(SIGNERS[:NEED])
b.mint(3, "Mallory", 100)
print(f"forged mint 100 vault {b.vault} supply {b.supply()}")
assert b.supply() == 106 and b.vault == 6
assert b.burn("Mallory", 6)
print(f"mallory_burns 6 vault {b.vault} supply {b.supply()}")
# the honest holders now try to leave
for who in ("Alice", "Carol"):
    assert not b.burn(who, b.wrapped[who])
    print(f"unpaid {who} {b.wrapped[who]}")
assert b.vault == 0 and b.home["Mallory"] == 6 and b.wrapped["Alice"] + b.wrapped["Carol"] == 6

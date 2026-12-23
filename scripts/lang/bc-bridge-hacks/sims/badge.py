"""Toy of the Wormhole bug: the verifier reads a record from whatever account it is handed."""

GUARDIANS = 19
NEED = 13
assert 3 * NEED > 2 * GUARDIANS and 3 * (NEED - 1) <= 2 * GUARDIANS   # smallest count over two thirds

SYSTEM_RECORD = "instructions-sysvar"   # written only by the chain's runtime


def account(address, signatures_checked):
    return {"address": address, "checked": signatures_checked}


def verify_old(acc):
    """Trusts the contents. Never asks which account this is."""
    return acc["checked"] >= NEED


def verify_fixed(acc):
    return acc["address"] == SYSTEM_RECORD and acc["checked"] >= NEED


honest = account(SYSTEM_RECORD, 13)
empty = account(SYSTEM_RECORD, 0)
fake = account("made-by-mallory", 13)   # no guardian signed anything

assert verify_old(honest) and verify_fixed(honest)
assert not verify_old(empty) and not verify_fixed(empty)
assert verify_old(fake) and not verify_fixed(fake)
print("guardians", GUARDIANS, "need", NEED)
print("real record 13 old", verify_old(honest), "fixed", verify_fixed(honest))
print("real record 0 old", verify_old(empty), "fixed", verify_fixed(empty))
print("fake record 13 old", verify_old(fake), "fixed", verify_fixed(fake))

# Token counts from Wormhole's incident report: minted with nothing locked, then partly redeemed.
MINTED, REDEEMED = 120_000, 93_750
assert REDEEMED < MINTED
print("minted", MINTED, "redeemed on ethereum", REDEEMED)

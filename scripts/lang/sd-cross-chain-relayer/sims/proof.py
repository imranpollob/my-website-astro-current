"""The far contract checks the committee's proof, not the courier."""
from _facts import GUARDIANS, QUORUM, TAMPERED_AMOUNT
from _far import Far, attest, lock

alice = lock(1)
far = Far()
assert far.deliver(alice, {}) == "bad proof"                                   # a relayer's word alone
assert far.deliver(alice, attest(alice, range(QUORUM - 1))) == "bad proof"
assert far.deliver(dict(alice, amount=TAMPERED_AMOUNT), attest(alice, range(QUORUM))) == "bad proof"   # changed on the way
assert far.deliver(alice, attest(alice, range(QUORUM))) == "minted"

forged = lock(99, to="Mallory", amount=10_000)            # never locked on the home chain
assert far.deliver(forged, attest(forged, range(QUORUM - 1))) == "bad proof"
assert far.deliver(forged, attest(forged, range(QUORUM))) == "minted"          # thirteen stolen keys pass

print(f"committee {GUARDIANS} needs {QUORUM}")
print(f"{QUORUM - 1} signatures: refused")
print(f"amount changed on the way: refused")
print(f"{QUORUM} signatures: minted")
print(f"forged message with {QUORUM} stolen keys: minted")

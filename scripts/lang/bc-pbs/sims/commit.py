"""A header commits to the body: change one transaction and the fingerprint no longer matches."""
from _pbs import BODY, commitment, keccak256, short

# Keccak known-answer vector: the hash of the empty string (Ethereum's empty-code hash).
assert keccak256(b"") == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"

signed = commitment(BODY)
swapped = commitment(["tx one", "tx 2 by Mallory", "tx three"])
reordered = commitment([BODY[1], BODY[0], BODY[2]])
assert commitment(list(BODY)) == signed
assert swapped != signed and reordered != signed, "a changed or reordered body does not match the header"

print(f"signed {short(signed)}")
print(f"changed {short(swapped)}")
print(f"reordered {short(reordered)}")

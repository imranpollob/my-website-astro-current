"""The same 32 bytes on three curves: three public keys, and no signature crosses over."""
from _curves import NAMES, SECRET, public_hex, sign, verify

MESSAGE = b"send 1 coin to bob"
assert len(SECRET) == 32
pubs = {n: public_hex(n) for n in NAMES}
assert len(set(pubs.values())) == 3
for n in NAMES:
    print(f"{n}: public key starts {pubs[n]}")

sigs = {n: sign(n, MESSAGE) for n in NAMES}
assert all(len(s) == 64 for s in sigs.values())
matrix = {(signer, checker): verify(checker, MESSAGE, sigs[signer]) for signer in NAMES for checker in NAMES}
for signer in NAMES:
    print(f"signed on {signer}: " + ", ".join(f"{c} {'ok' if matrix[signer, c] else 'no'}" for c in NAMES))
assert all(matrix[a, b] == (a == b) for a in NAMES for b in NAMES)

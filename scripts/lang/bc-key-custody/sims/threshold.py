"""The toy threshold signature the walk card shows: two partial signatures add into one."""
import hashlib

from _share import NAMES, SECRET, SHARES
from _toysig import MSG, PUB, SIGNERS, g, p, q, sign, verify

# known-answer vector for the hash used in the challenge (FIPS 180 example "abc")
assert hashlib.sha256(b"abc").hexdigest() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
assert pow(g, q, p) == 1 and g != 1

r, e, part, sig = sign()
assert e != 0
print(f"toy group: p={p}, order q={q}, g={g}")
print(f"public key {PUB}, message {MSG!r}")
for i in SIGNERS:
    print(f"{NAMES[i]} share {SHARES[i]} -> part {part[i]}")
    assert part[i] != SHARES[i]
print(f"signature (R={sig[0]}, z={sig[1]}), z = {' + '.join(str(part[i]) for i in SIGNERS)} mod {q}")
assert sig[1] == sum(part.values()) % q
assert verify(PUB, MSG, sig)
print("ordinary one-key check: valid")

# one part alone is not a signature, and a changed message fails
for i in SIGNERS:
    assert not verify(PUB, MSG, (r, part[i]))
assert not verify(PUB, "pay Mallory 1", sig)
print("one part alone: invalid. changed message: invalid")

# the same secret signing alone would be checked by the very same function
k = 5
R = pow(g, k, p)
from _toysig import challenge
assert verify(PUB, MSG, (R, (k + challenge(R, PUB, MSG) * SECRET) % q))

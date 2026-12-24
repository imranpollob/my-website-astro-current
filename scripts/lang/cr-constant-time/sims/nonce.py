"""Why a shorter nonce finishes early, and why a fixed (RFC 6979) nonce does not help. A toy timing model.

Model, after the Minerva page: each bit of the nonce is one more turn of the signing loop, so the time is the
nonce's bit length. The fastest signatures then have the shortest nonces. The real attack then solves for the key
with lattice methods; that step is not simulated here.
"""
import random

from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS

Q = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551     # P-256 group order (RFC 6979 A.2.5)
BITS = Q.bit_length()
assert BITS == 256

rng = random.Random(7)
nonces = [rng.randrange(1, Q) for _ in range(2000)]
loops = sorted(k.bit_length() for k in nonces)
fastest = loops[:20]
short = [BITS - n for n in fastest]
print("2000 signatures, fastest 20 loop counts from", fastest[0], "to", fastest[-1])
print(f"each of those 20 nonces is at least {min(short)} bits short of {BITS}")
assert min(short) == 5 and (fastest[0], fastest[-1]) == (243, 251)
assert all(k.bit_length() <= 251 for k in sorted(nonces, key=int.bit_length)[:20])
for z in (0, 1, 2):
    count = sum(BITS - k.bit_length() == z for k in nonces)
    print(f"{z} leading zero bits: {count} of 2000 (about one in {2 ** (z + 1)})")
    assert abs(count - 2000 / 2 ** (z + 1)) < 80

# Two loops for the figure: a full length nonce and a shorter one.
print("loop turns: full nonce", BITS, "short nonce", fastest[0])

# RFC 6979 A.2.5: the same message gives the same nonce, so the same signature, every time.
x = 0xC9AFA9D845BA75166B5C215767B1D6934E50C3DB36E89B127B8A622B120F6721
key = ECC.construct(curve="P-256", d=x)
k = 0xA6E3C57DD01ABE90086538398355DD4C3B17AA873382B0F24D6129493D8AAD60
sigs = {DSS.new(key, "deterministic-rfc6979").sign(SHA256.new(b"sample")) for _ in range(3)}
assert len(sigs) == 1
r = int.from_bytes(sigs.pop()[:32], "big")
assert r == 0xEFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716
assert r == int((ECC.construct(curve="P-256", d=k).pointQ.x)) % Q
print("RFC 6979, message 'sample' signed 3 times: one signature, so the same nonce every time")

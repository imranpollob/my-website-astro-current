"""Toy 2-of-3 threshold Schnorr (simplified, not full FROST): S1 and S3 sign, S2 stays off."""
from _toy import *

*_, shares, key = keygen()
sig = sign(shares, key, (1, 3))
assert verify(sig, key)
for pair in ((1, 2), (1, 3), (2, 3)):
    assert verify(sign(shares, key, pair), key)
for i in SERVERS:                                   # one server alone cannot
    assert not verify(sign(shares, key, (i,)), key)
assert not verify(sig, key, "pay Mallory 1")
for i in (1, 3):
    print(f"S{i}: weight {weight(i, (1, 3))}, nonce point {sig['points'][i]}, partial {sig['parts'][i]}")
print("joint nonce point", sig["r"], "challenge", sig["e"], "signature s", sig["s"], "verifies")

"""Sign the same message twice with the same key: does the signature repeat?"""
import _wallet as W

# ECDSA with a fresh secret number each time: two different signatures, both valid.
e1, e2 = W.ecdsa_random(1), W.ecdsa_random(2)
assert e1 != e2 and W.ecdsa_ok(e1) and W.ecdsa_ok(e2) and e1[:32] != e2[:32]
# Deterministic ECDSA (RFC 6979): the same bytes every time.
d1, d2 = W.ecdsa_derived(), W.ecdsa_derived()
assert d1 == d2 and W.ecdsa_ok(d1)
# Ed25519: derived from the key and the message, so the same bytes every time.
a, b = W.ed_sign(), W.ed_sign()
assert a == b and W.ed_ok(a)
assert W.ed_sign(W.MESSAGE + b"!") != a
# BIP-340 Schnorr: the nonce also takes auxiliary randomness.
s1, s2, s3 = (W.schnorr_sign(bytes([n]) * 32) for n in (1, 2, 1))
assert s1 != s2 and s1 == s3 and W.schnorr_ok(s1) and W.schnorr_ok(s2)
# One changed byte in the message fails every check.
other = b"withdraw 9 coin to Bob"
assert not W.ecdsa_ok(e1, other) and not W.ed_ok(a, other)

print("ecdsa random   ", e1[:4].hex(), e1[32:36].hex(), "|", e2[:4].hex(), e2[32:36].hex())
print("ecdsa derived  ", d1[:4].hex(), d1[32:36].hex(), "| same twice")
print("ed25519        ", a[:4].hex(), a[32:36].hex(), "| same twice")
print("schnorr aux 1,2", s1[:4].hex(), s1[32:36].hex(), "|", s2[:4].hex(), s2[32:36].hex())

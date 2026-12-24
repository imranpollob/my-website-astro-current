"""Toy curve: why a derived nonce is unsafe when two parties sign together (BIP-327, BIP-340).

Alice derives the nonce from the key and the message only. Mallory, the other signer, asks twice for the
same message, with a different nonce point each time. The challenge changes, the nonce does not, and two answers give the key.
"""
import _toy as T

j = T.joint()
BOB_SECOND = 4                                    # Mallory's other one-time number
r2 = T.add(j["ra"], T.mul(BOB_SECOND))
e1, e2 = j["e"], T.challenge(r2, j["key"], T.MSG)
s1, s2 = j["sa"], T.schnorr_part(T.A_NONCE, e2, T.A_KEY)
assert e1 != e2 and s1 != s2
found = (s1 - s2) * pow(e1 - e2, -1, T.N) % T.N
assert found == T.A_KEY
print("same nonce", T.A_NONCE, "challenges", e1, e2, "answers", s1, s2)
print("(s1 - s2) / (e1 - e2) mod 31 =", found)

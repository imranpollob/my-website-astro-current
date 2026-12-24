"""Toy curve: three ways to derive a nonce. Only key plus message is safe.

The derived nonce here is a plain toy hash, to show which inputs matter. It is not RFC 6979.
"""
import _toy as T

pub = T.mul(T.KEY)


def toy_nonce(*parts):
    return T.h("|".join(parts)) % (T.N - 1) + 1


# 1. From the message only: the message is public, so anyone recomputes the nonce. One signature is enough.
m = T.MSG1
k = toy_nonce(m)
r, s = T.sign(T.KEY, k, m)
found = (s * toy_nonce(m) - T.h(m)) * pow(r, -1, T.N) % T.N
assert found == T.KEY

# 2. From the key only: every message gets the same nonce, so two signatures give the key.
k1, k2 = toy_nonce(str(T.KEY)), toy_nonce(str(T.KEY))
assert k1 == k2
got = T.recover(T.MSG1, T.sign(T.KEY, k1, T.MSG1), T.MSG2, T.sign(T.KEY, k2, T.MSG2))
assert got is not None and got[1] == T.KEY

# 3. From the key and the message: a new message gets a new nonce, the same message the same one.
a, b = toy_nonce(str(T.KEY), T.MSG1), toy_nonce(str(T.KEY), T.MSG2)
assert a != b and a == toy_nonce(str(T.KEY), T.MSG1)
sa, sb = T.sign(T.KEY, a, T.MSG1), T.sign(T.KEY, b, T.MSG2)
assert sa[0] != sb[0] and T.recover(T.MSG1, sa, T.MSG2, sb) is None

print("message only: nonce anyone can rebuild, key from one signature:", found)
print("key only: nonce", k1, "for every message, key from two signatures:", got[1])
print("key and message: nonces", a, "and", b)

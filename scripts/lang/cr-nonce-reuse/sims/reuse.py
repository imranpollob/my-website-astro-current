"""Toy curve: two ECDSA signatures with the same nonce give away the private key."""
import _toy as T

pub = T.mul(T.KEY)
sig1, sig2 = T.sign(T.KEY, T.NONCE, T.MSG1), T.sign(T.KEY, T.NONCE, T.MSG2)
assert T.verify(pub, T.MSG1, sig1) and T.verify(pub, T.MSG2, sig2)
assert sig1[0] == sig2[0] and sig1[1] != sig2[1] and T.h(T.MSG1) != T.h(T.MSG2)

# One signature: one equation, two unknowns. Many (nonce, key) pairs fit it.
one, two = T.fits(T.MSG1, sig1), T.fits(T.MSG2, sig2)
assert len(one) == len(two) >= 29 and (T.NONCE, T.KEY) in one
# Every nonce has at most one key, so the equation alone rules out no nonce.
assert len({k for k, _ in one}) == len(one)
# Both equations together: exactly one pair is left.
both = sorted(set(one) & set(two))
assert both == [(T.NONCE, T.KEY)]

# The same answer by two steps of arithmetic, using only public values.
k, d = T.recover(T.MSG1, sig1, T.MSG2, sig2)
assert (k, d) == (T.NONCE, T.KEY) and T.mul(d) == pub

# With the key, a new signature of the attacker's own message passes the same check.
forged = T.sign(d, 9, "send all to Mallory")
assert T.verify(pub, "send all to Mallory", forged)

# The same message with the same nonce is the very same signature: one equation, twice.
again = T.sign(T.KEY, T.NONCE, T.MSG1)
assert again == sig1 and T.recover(T.MSG1, sig1, T.MSG1, again) is None
assert sorted(set(one) & set(T.fits(T.MSG1, again))) == one

# A list of signatures from one key: only the planted pair shares its first half.
LIST = [("pay Dan 4", 6), (T.MSG1, T.NONCE), ("pay Eve 7", 9), (T.MSG2, T.NONCE), ("pay Fay 3", 4)]
rows = [(m, T.sign(T.KEY, n, m)) for m, n in LIST]
firsts = [s[0] for _, s in rows]
assert sorted(r for r in set(firsts) if firsts.count(r) > 1) == [sig1[0]] and firsts.count(sig1[0]) == 2

print("public key", pub)
print("message 1", repr(T.MSG1), "hash", T.h(T.MSG1), "signature", sig1)
print("message 2", repr(T.MSG2), "hash", T.h(T.MSG2), "signature", sig2)
print("pairs that fit one equation", len(one), "| fit both", both)
print("two steps: nonce", k, "key", d)
print("list first halves", firsts)

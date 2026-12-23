"""A toy 2-of-3 threshold Schnorr signature over a tiny group. Not secure: real schemes such as FROST
add protections and use a huge group. It shows one thing: two parties can each sign with a share, the
parts add up to one signature, an ordinary check accepts it, and the shares are never added together.
"""
import hashlib
import random

from _share import SECRET, SHARES, lagrange_at_zero

q = 101                              # order of the group, the same field the shares live in
p = 607                              # 607 = 6 * 101 + 1, so there is a subgroup of order 101
g = next(x for x in (pow(h, (p - 1) // q, p) for h in range(2, p)) if x != 1)
PUB = pow(g, SECRET, p)              # the one public key everyone sees
MSG = "pay Bob 1"
SIGNERS = (1, 3)                     # Alice and Carol


def challenge(r, pub, msg):
    return int.from_bytes(hashlib.sha256(f"{r}|{pub}|{msg}".encode()).digest(), "big") % q


def verify(pub, msg, sig):
    """The ordinary one-key Schnorr check. It knows nothing about shares."""
    r, z = sig
    return pow(g, z, p) == r * pow(pub, challenge(r, pub, msg), p) % p


def sign(signers=SIGNERS, msg=MSG):
    rng = random.Random(7)
    nonce = {i: rng.randrange(1, q) for i in signers}          # each party's own fresh random number
    r = 1
    for i in signers:
        r = r * pow(g, nonce[i], p) % p                        # only g^nonce is published
    e = challenge(r, PUB, msg)
    weight = {i: lagrange_at_zero(i, signers, q) for i in signers}
    part = {i: (nonce[i] + e * weight[i] * SHARES[i]) % q for i in signers}
    return r, e, part, (r, sum(part.values()) % q)

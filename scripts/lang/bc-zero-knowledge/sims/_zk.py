"""Shared by the bc-zero-knowledge sims: the cave game and Schnorr's protocol on a toy group.

Notation as in RFC 8235, sections 2.2 and 2.3: public key A = g^a, commitment V = g^v,
challenge c, response r = v - a*c mod q, and the check V == g^r * A^c mod p.
"""
import hashlib
import random

# A TOY group, small enough to search by hand. p = 2q + 1, and g generates the subgroup of prime order q.
P, Q, G = 2039, 1019, 4
T_BITS = 4
CHALLENGES = 2 ** T_BITS  # 16 toy challenges, fewer than q


def is_prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def public(a):
    return pow(G, a, P)


def response(a, v, c):
    return (v - a * c) % Q


def check(A, V, c, r):
    return V == pow(G, r, P) * pow(A, c, P) % P


def fake(A, c, r):
    """Choose the challenge and response first, then work out a commitment that fits them."""
    return pow(G, r, P) * pow(A, c, P) % P


def recover(c1, r1, c2, r2):
    """The secret, from two answers to one commitment (RFC 8235, section 6)."""
    return (r1 - r2) * pow((c2 - c1) % Q, -1, Q) % Q


def challenge(*items):
    """A toy Fiat-Shamir challenge: SHA-256 over length-prefixed items, cut to T_BITS bits."""
    data = b""
    for item in items:
        raw = str(item).encode()
        data += len(raw).to_bytes(4, "big") + raw
    return int.from_bytes(hashlib.sha256(data).digest(), "big") % CHALLENGES


# ---------- the toy run every card shows ----------
def example():
    rng = random.Random(7)
    a = rng.randrange(1, Q)
    v = rng.randrange(1, Q)
    c = rng.randrange(1, CHALLENGES)
    c2 = (c + 5) % CHALLENGES
    return {"a": a, "A": public(a), "v": v, "V": public(v), "c": c, "r": response(a, v, c),
            "c2": c2, "r2": response(a, v, c2)}

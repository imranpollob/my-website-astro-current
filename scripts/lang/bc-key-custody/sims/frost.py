"""Official known-answer check, RFC 9591 appendix E.1: the shares lie on a line through the group
secret, any two rebuild it, and the 2-of-3 threshold signature passes a plain RFC 8032 Ed25519 check.
"""
import hashlib

from _frost_vectors import V
from _share import rebuild

p = 2**255 - 19
L = 2**252 + 27742317777372353535851937790883648493
d = -121665 * pow(121666, -1, p) % p
le = lambda h: int.from_bytes(bytes.fromhex(h), "little")


def add(P, Q):
    (x1, y1), (x2, y2) = P, Q
    t = d * x1 * x2 * y1 * y2 % p
    return ((x1 * y2 + x2 * y1) * pow(1 + t, -1, p) % p, (y1 * y2 + x1 * x2) * pow(1 - t, -1, p) % p)


def mul(k, P):
    out = (0, 1)
    while k:
        if k & 1:
            out = add(out, P)
        P = add(P, P)
        k >>= 1
    return out


def recover(y, sign):
    x2 = (y * y - 1) * pow(d * y * y + 1, -1, p) % p
    x = pow(x2, (p + 3) // 8, p)
    if (x * x - x2) % p:
        x = x * pow(2, (p - 1) // 4, p) % p
    assert (x * x - x2) % p == 0
    return p - x if x & 1 != sign else x


def decode(b):
    n = int.from_bytes(b, "little")
    y = n & ((1 << 255) - 1)
    return (recover(y, n >> 255), y)


def encode(P):
    x, y = P
    return (y | ((x & 1) << 255)).to_bytes(32, "little")


B = decode(bytes.fromhex("58" + "66" * 31))  # the Ed25519 base point

secret = le(V["group_secret_key"])
slope = le(V["coefficient_1"])
shares = {i: le(V[f"share_{i}"]) for i in (1, 2, 3)}
assert all(shares[i] == (secret + slope * i) % L for i in shares)
for a, b in ((1, 2), (1, 3), (2, 3)):
    assert rebuild({a: shares[a], b: shares[b]}, L) == secret
print("RFC 9591 E.1: 3 shares on one line, every pair rebuilds the group secret")

pub = bytes.fromhex(V["group_public_key"])
assert encode(mul(secret, B)) == pub
sig = bytes.fromhex(V["sig"])
R, S = sig[:32], int.from_bytes(sig[32:], "little")
assert (le(V["sig_share_1"]) + le(V["sig_share_3"])) % L == S
print("the signature's second half is the sum of signer 1's and signer 3's parts")

msg = bytes.fromhex(V["message"])
k = int.from_bytes(hashlib.sha512(R + pub + msg).digest(), "little") % L
assert mul(S, B) == add(decode(R), mul(k, decode(pub)))
print("plain Ed25519 verification of the threshold signature: valid")

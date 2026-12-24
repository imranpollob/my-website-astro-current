"""TOY CURVE ONLY: y^2 = x^3 + 7 over the numbers mod 43, the picture curve of the Blockchain keys short.

31 points in all, so every key and every nonce can be tried. It shows the shape of the ECDSA arithmetic
and nothing else. Real signing uses a library (see rfc6979.py).
"""
import hashlib

P, N, G = 43, 31, (2, 12)
KEY = 13                                    # the wallet's toy private key (as in Parts 5 and 6)
MSG1, MSG2 = "pay Bob 5", "pay Carol 2"     # two toy withdrawals
NONCE = 5                                   # the one-time number that gets used twice


def add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0:
        return None
    if a == b:
        lam = 3 * a[0] * a[0] * pow(2 * a[1], -1, P)
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, P)
    x = (lam * lam - a[0] - b[0]) % P
    return (x, (lam * (a[0] - x) - a[1]) % P)


def mul(k, point=G):
    out = None
    for _ in range(k % N):
        out = add(out, point)
    return out


def h(text):
    """Toy message hash: SHA-256 kept below 31."""
    return int.from_bytes(hashlib.sha256(text.encode()).digest(), "big") % N


def r_of(k):
    """The first half of a signature. It depends on the nonce and nothing else."""
    return mul(k)[0] % N


def sign(d, k, msg):
    """ECDSA on the toy curve: r from the nonce, s = k^-1 (z + r d)."""
    r = r_of(k)
    s = pow(k, -1, N) * (h(msg) + r * d) % N
    assert r and s
    return r, s


def verify(pub, msg, sig):
    r, s = sig
    w = pow(s, -1, N)
    point = add(mul(h(msg) * w % N), mul(r * w % N, pub))
    return point is not None and point[0] % N == r


def recover(msg1, sig1, msg2, sig2):
    """The two-step solve from public values only: nonce first, then key. None if there is nothing to solve."""
    (r1, s1), (r2, s2) = sig1, sig2
    if r1 != r2 or (s1 - s2) % N == 0:
        return None
    k = (h(msg1) - h(msg2)) * pow(s1 - s2, -1, N) % N
    d = (s1 * k - h(msg1)) * pow(r1, -1, N) % N
    return k, d


def fits(msg, sig):
    """Every (nonce, key) pair that satisfies the one equation s k = z + r d, keys and nonces 1..30."""
    r, s = sig
    return [(k, d) for k in range(1, N) for d in range(1, N) if (s * k - h(msg) - r * d) % N == 0]

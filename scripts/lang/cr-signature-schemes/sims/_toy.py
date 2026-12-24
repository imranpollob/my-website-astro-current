"""TOY CURVE ONLY: y^2 = x^3 + 7 over the numbers mod 43, the picture curve of the Blockchain keys short.

31 points in all, so every key can be tried by hand. It shows the shape of the arithmetic, nothing else:
real signing uses the libraries (see _wallet.py).
"""
import hashlib

P, N, G = 43, 31, (2, 12)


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


def challenge(nonce_point, key_point, message):
    """The toy challenge: a hash of nonce point, public key and message, kept between 1 and 30."""
    data = f"{nonce_point}{key_point}{message}".encode()
    return int.from_bytes(hashlib.sha256(data).digest(), "big") % (N - 1) + 1


def schnorr_part(nonce, e, key):
    """s = k + e*d, the whole of a Schnorr signature's arithmetic."""
    return (nonce + e * key) % N


def schnorr_ok(s, nonce_point, key_point, e):
    return mul(s) == add(nonce_point, mul(e, key_point))


def ecdsa_s(nonce, z, r, key):
    """s = k^-1 (z + r*d): it divides by the nonce."""
    return pow(nonce, -1, N) * (z + r * key) % N


# ---------- two signers, one signature (used by add.py, reuse.py and figures.py) ----------
# In reuse.py the second signer is Mallory instead of Bob.
MSG = "pay Carol 1"
A_KEY, B_KEY = 13, 8          # Alice's and Bob's toy private keys
A_NONCE, B_NONCE = 6, 3       # their one-time numbers


def joint():
    """Alice and Bob sign together: one joint nonce point, one challenge, two halves that add."""
    pa, pb = mul(A_KEY), mul(B_KEY)
    ra, rb = mul(A_NONCE), mul(B_NONCE)
    key, nonce_point = add(pa, pb), add(ra, rb)
    e = challenge(nonce_point, key, MSG)
    sa, sb = schnorr_part(A_NONCE, e, A_KEY), schnorr_part(B_NONCE, e, B_KEY)
    return {"pa": pa, "pb": pb, "ra": ra, "rb": rb, "key": key, "r": nonce_point, "e": e,
            "sa": sa, "sb": sb, "s": (sa + sb) % N}


def apart():
    """Alice and Bob sign separately, each with their own challenge, then add the two signatures."""
    j = joint()
    ea, eb = challenge(j["ra"], j["pa"], MSG), challenge(j["rb"], j["pb"], MSG)
    sa, sb = schnorr_part(A_NONCE, ea, A_KEY), schnorr_part(B_NONCE, eb, B_KEY)
    return {"ea": ea, "eb": eb, "sa": sa, "sb": sb, "s": (sa + sb) % N}


def ecdsa_joint():
    """The same trick tried on ECDSA: same joint nonce point, halves added."""
    j = joint()
    z = challenge(None, None, MSG)  # the toy message hash
    r = j["r"][0] % N
    sa = ecdsa_s(A_NONCE, z, r, A_KEY)
    sb = ecdsa_s(B_NONCE, z, r, B_KEY)
    real = ecdsa_s((A_NONCE + B_NONCE) % N, z, r, (A_KEY + B_KEY) % N)
    return {"z": z, "r": r, "sa": sa, "sb": sb, "sum": (sa + sb) % N, "real": real}


def ecdsa_ok(s, r, z, key_point):
    w = pow(s, -1, N)
    point = add(mul(z * w), mul(r * w, key_point))
    return point is not None and point[0] % N == r

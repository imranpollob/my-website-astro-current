"""TOY CURVE ONLY: y^2 = x^3 + 7 over the numbers mod 43, the picture curve of the Blockchain keys short.

31 points in all, so every value can be checked by hand. It shows the shape of the arithmetic, nothing else.
The signing below is a toy threshold Schnorr: it leaves out FROST's second nonce and binding factor,
and the commit and proof steps a real distributed key generation needs (see lastmover.py).
"""
import hashlib
import random

P, N, G = 43, 31, (2, 12)
SERVERS = (1, 2, 3)
MSG = "pay Carol 1"
Z = 9                 # the number only the last mover knows (lastmover.py)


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


def total(points):
    out = None
    for p in points:
        out = add(out, p)
    return out


def challenge(nonce_point, key_point, message):
    data = f"{nonce_point}{key_point}{message}".encode()
    return int.from_bytes(hashlib.sha256(data).digest(), "big") % (N - 1) + 1


def weight(i, signers):
    """Lagrange weight of server i's share, at x = 0."""
    w = 1
    for j in signers:
        if j != i:
            w = w * j * pow(j - i, -1, N) % N
    return w


def combine(shares):
    """What the whole key would be. Only used inside checks: no server ever runs this."""
    return sum(weight(i, shares) * s for i, s in shares.items()) % N


def keygen(seed=7):
    """Distributed key generation. Each server draws its own line a + b*x (mod 31)."""
    rng = random.Random(seed)
    lines = {i: (rng.randrange(1, N), rng.randrange(1, N)) for i in SERVERS}      # private to server i
    public = {i: (mul(a), mul(b)) for i, (a, b) in lines.items()}                  # published by server i
    pieces = {(i, j): (lines[i][0] + lines[i][1] * j) % N for i in SERVERS for j in SERVERS}   # i sends j
    shares = {j: sum(pieces[i, j] for i in SERVERS) % N for j in SERVERS}          # kept by server j
    key = total(public[i][0] for i in SERVERS)                                     # anyone can add these
    return lines, public, pieces, shares, key


def piece_ok(piece, j, commit):
    """Server j checks a piece against the sender's two public points (verifiable secret sharing)."""
    a_point, b_point = commit
    return mul(piece) == add(a_point, mul(j, b_point))


def sign(shares, key, signers, seed=3, message=MSG):
    """Two rounds: nonce points, then partial signatures. Returns everything a card shows."""
    rng = random.Random(seed)
    nonces = {i: rng.randrange(1, N) for i in signers}
    points = {i: mul(nonces[i]) for i in signers}
    r = total(points.values())
    e = challenge(r, key, message)
    parts = {i: (nonces[i] + e * weight(i, signers) * shares[i]) % N for i in signers}
    return {"points": points, "r": r, "e": e, "parts": parts, "s": sum(parts.values()) % N}


def verify(sig, key, message=MSG):
    """The ordinary single-signer check: s*G = R + e*Y."""
    e = challenge(sig["r"], key, message)
    return mul(sig["s"]) == add(sig["r"], mul(e, key))


def refresh(shares, seed=1):
    """Each server deals pieces of a line worth zero at x = 0, so the key cannot move."""
    rng = random.Random(seed)
    slopes = {i: rng.randrange(1, N) for i in SERVERS}
    pieces = {(i, j): slopes[i] * j % N for i in SERVERS for j in SERVERS}
    new = {j: (shares[j] + sum(pieces[i, j] for i in SERVERS)) % N for j in SERVERS}
    return pieces, new

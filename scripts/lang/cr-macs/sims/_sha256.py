"""SHA-256 (FIPS 180-4) in plain Python, only to show length extension on a toy.

Python's hashlib cannot start from a given state, and that is exactly what the attack does.
sims/extend.py checks this against hashlib before using it. Never use it to protect anything.
"""


def _primes(n):
    out, k = [], 2
    while len(out) < n:
        if all(k % p for p in out):
            out.append(k)
        k += 1
    return out


def _frac_root(p, r):
    """First 32 bits of the fractional part of the r-th root of p, with integers only."""
    x = p << (32 * r)
    lo, hi = 0, 1 << 40
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** r <= x:
            lo = mid
        else:
            hi = mid - 1
    return lo & 0xFFFFFFFF


H0 = [_frac_root(p, 2) for p in _primes(8)]
K = [_frac_root(p, 3) for p in _primes(64)]


def _rot(x, n):
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def compress(state, block):
    w = [int.from_bytes(block[i:i + 4], "big") for i in range(0, 64, 4)]
    for i in range(16, 64):
        s0 = _rot(w[i - 15], 7) ^ _rot(w[i - 15], 18) ^ (w[i - 15] >> 3)
        s1 = _rot(w[i - 2], 17) ^ _rot(w[i - 2], 19) ^ (w[i - 2] >> 10)
        w.append((w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF)
    a, b, c, d, e, f, g, h = state
    for i in range(64):
        t1 = (h + (_rot(e, 6) ^ _rot(e, 11) ^ _rot(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + w[i]) & 0xFFFFFFFF
        t2 = ((_rot(a, 2) ^ _rot(a, 13) ^ _rot(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) & 0xFFFFFFFF
        a, b, c, d, e, f, g, h = (t1 + t2) & 0xFFFFFFFF, a, b, c, (d + t1) & 0xFFFFFFFF, e, f, g
    return [(x + y) & 0xFFFFFFFF for x, y in zip(state, (a, b, c, d, e, f, g, h))]


def padding(length):
    """The bytes SHA-256 adds after a message of this many bytes."""
    return b"\x80" + b"\x00" * ((55 - length) % 64) + (length * 8).to_bytes(8, "big")


def sha256(data, state=None, done=0):
    """Hash data. With state and done, carry on from an earlier digest that had consumed done bytes."""
    data = data + padding(done + len(data))
    state = list(state or H0)
    for i in range(0, len(data), 64):
        state = compress(state, data[i:i + 64])
    return b"".join(x.to_bytes(4, "big") for x in state)


def extend(digest, old_length, suffix):
    """From SHA-256(m) and len(m) alone: (the padding to insert, SHA-256(m + padding + suffix))."""
    glue = padding(old_length)
    state = [int.from_bytes(digest[i:i + 4], "big") for i in range(0, 32, 4)]
    return glue, sha256(suffix, state, old_length + len(glue))

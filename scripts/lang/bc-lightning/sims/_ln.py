"""Shared pieces of the Lightning sims: SHA-256 and BOLT 3's per-commitment secret generator."""
import hashlib

FIRST_INDEX = 2**48 - 1  # BOLT 3: the first secret has this index, then it counts down


def sha256(data):
    return hashlib.sha256(data).digest()


def generate_from_seed(seed, index):
    """BOLT 3, "Per-commitment Secret Requirements"."""
    p = bytearray(seed)
    for b in range(47, -1, -1):
        if index >> b & 1:
            p[b // 8] ^= 1 << (b % 8)
            p = bytearray(sha256(bytes(p)))
    return bytes(p)


def commitment_secret(seed, state):
    return generate_from_seed(seed, FIRST_INDEX - state)

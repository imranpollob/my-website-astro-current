"""How many neighbour hashes one proof carries: sixteen-way nodes against two-way nodes.

65,536 random 256-bit paths (toy accounts). For 1,000 of them, walk down until the path is
alone and count the occupied neighbour slots on the way. Only occupied slots carry a hash.
Node headers and the account record itself are not counted.
"""
import random
from bisect import bisect_left

N, SAMPLE = 65_536, 1_000
rng = random.Random(7)
keys = sorted(rng.getrandbits(256) for _ in range(N))
assert len(set(keys)) == N


def occupied(prefix, bits):
    """Is there any key whose first `bits` bits equal prefix?"""
    lo = prefix << (256 - bits)
    i = bisect_left(keys, lo)
    return i < N and keys[i] >> (256 - bits) == prefix


def count(key, lo, hi):
    """Keys in the subtree of key's first bits (capped at two: we only need to know if alone)."""
    i = bisect_left(keys, lo)
    return sum(1 for k in keys[i:i + 2] if k < hi)


def siblings(key, step):
    found, bits = 0, 0
    while True:
        lo = key >> (256 - bits) << (256 - bits) if bits else 0
        if count(key, lo, lo + (1 << (256 - bits))) == 1:
            return found
        prefix = key >> (256 - bits) if bits else 0
        mine = (key >> (256 - bits - step)) & ((1 << step) - 1)
        found += sum(1 for d in range(1 << step) if d != mine and occupied(prefix << step | d, bits + step))
        bits += step


picks = rng.sample(keys, SAMPLE)
wide = sum(siblings(k, 4) for k in picks) / SAMPLE
two = sum(siblings(k, 1) for k in picks) / SAMPLE
assert round(two) == 16 and 45 <= wide <= 75 and wide > 3 * two
print(f"accounts: {N}")
print(f"sixteen-way: {round(wide)} hashes, {round(wide) * 32} bytes")
print(f"two-way: {round(two)} hashes, {round(two) * 32} bytes")

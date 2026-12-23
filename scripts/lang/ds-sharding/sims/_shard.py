"""Shared toy pieces: a stable hash, the two placement rules, and a small indexer's transfers."""
import bisect
import hashlib
import random

BLOCKS = 3000            # blocks 1..BLOCKS are stored
PER_BLOCK = 300          # token transfers in each block (made up)
ADDRESSES = 10_000       # distinct addresses in the toy
SHARDS = ("S1", "S2", "S3")
RANGES = ((1, 1000), (1001, 2000), (2001, None))   # block ranges of S1, S2, S3


def h(key):
    """A stable 64-bit hash of a text key."""
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big")


def by_mod(key, n):
    return h(key) % n


def by_range(block):
    for i, (lo, hi) in enumerate(RANGES):
        if block >= lo and (hi is None or block <= hi):
            return i
    raise ValueError(block)


class Ring:
    """Consistent hashing: each server owns `points` places on a ring; a key goes to the next one clockwise."""

    def __init__(self, names, points):
        pairs = sorted((h(f"{n}#{i}"), n) for n in names for i in range(points))
        self.at = [p for p, _ in pairs]
        self.who = [n for _, n in pairs]

    def owner(self, key):
        return self.who[bisect.bisect_right(self.at, h(key)) % len(self.at)]


def transfers(first, last, pick, seed=7):
    """(block, index, sender, receiver) for every transfer in blocks first..last; pick(rng) gives an address."""
    rng = random.Random(seed)
    for block in range(first, last + 1):
        for i in range(PER_BLOCK):
            a = pick(rng)
            b = pick(rng)
            while b == a:
                b = pick(rng)
            yield block, i, f"addr-{a}", f"addr-{b}"


def even(rng):
    return rng.randrange(ADDRESSES)


def spread(counts):
    """Each count as a whole percentage of the total."""
    total = sum(counts)
    return [round(100 * c / total) for c in counts]

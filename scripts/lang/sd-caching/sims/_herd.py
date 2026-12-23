"""Helpers shared by stampede.py and figures.py."""
import random

KEYS, TTL = 1000, 60


def expiry_counts(jitter, seed=7):
    """Misses in each second after one thousand keys, all filled at second zero, each with ttl 60 plus or minus jitter."""
    r = random.Random(seed)
    per = {}
    for _ in range(KEYS):
        e = round(TTL * (1 + r.uniform(-jitter, jitter)))
        per[e] = per.get(e, 0) + 1
    return per

"""Toy pool of three nodes, one of them three blocks behind, and a gateway that picks at random.

How often does a receipt lookup for a recent payment come back empty? A node has a receipt only
if it has the block that holds the payment.
"""
import random

from story import HEADS

N = 30_000


def miss_share(age, rng, max_behind=None):
    """age: how many blocks below the head the payment sits."""
    head = max(HEADS.values())
    pool = [h for h in HEADS.values() if max_behind is None or head - h <= max_behind]
    return sum(rng.choice(pool) < head - age for _ in range(N)) / N


rng = random.Random(7)
for age in (0, 1, 2, 3):
    s = miss_share(age, rng)
    assert (0.32 < s < 0.35) if age < 3 else s == 0
    print(f"payment {age} blocks below the head: {s * 100:.0f} lookups in 100 find no receipt")
for age in (0, 1, 2, 3):
    s = miss_share(age, rng, max_behind=1)
    assert s == 0, (age, s)
print("skip nodes more than 1 block behind: 0 lookups in 100 find no receipt")

# Random lag: every node is 0 to 3 blocks behind at the moment it is asked.
for age in (0, 1, 2, 3):
    s = sum(rng.randint(0, 3) > age for _ in range(N)) / N
    assert abs(s - (3 - age) / 4) < 0.02, (age, s)
    print(f"random lag, payment {age} blocks below the head: {s * 100:.0f} lookups in 100 find no receipt")

"""A toy crowd of 60 home computers, each with a made-up upload speed. Not data about any real network.

A node keeps up if it can pass each block on to 8 peers within a quarter of the 12 second interval (a toy rule).
"""
import random

rng = random.Random(7)
SPEEDS = [round(2 ** rng.uniform(2, 9)) for _ in range(60)]        # 4 to 512 megabits per second
PEERS, WINDOW = 8, 3.0


def need(mb):
    return mb * 8 * PEERS / WINDOW              # megabits per second


def keeping_up(mb):
    return [s >= need(mb) for s in SPEEDS]


SIZES = (1, 4, 16)
counts = [sum(keeping_up(m)) for m in SIZES]
assert counts[0] > counts[1] > counts[2] > 0
print("speeds " + " ".join(map(str, SPEEDS)))
for m, c in zip(SIZES, counts):
    print(f"block {m} MB needs {need(m):.0f} Mbps keeping_up {c} of {len(SPEEDS)}")

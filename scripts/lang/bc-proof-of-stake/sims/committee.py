"""Toy committees: 16 validators shuffled with a fixed seed into 4 slots. Every validator gets exactly one turn.

Ethereum's real committees are much larger (target 128 members) and use the RANDAO-seeded shuffle.
"""
import random

VALIDATORS, SLOTS = 16, 4
order = list(range(1, VALIDATORS + 1))
random.Random(7).shuffle(order)
size = VALIDATORS // SLOTS
committees = [sorted(order[i * size:(i + 1) * size]) for i in range(SLOTS)]
seen = sorted(v for c in committees for v in c)
assert seen == list(range(1, VALIDATORS + 1))            # one turn each, nobody twice
assert all(len(c) == size for c in committees)

print(f"validators {VALIDATORS} slots {SLOTS}")
for i, c in enumerate(committees, 1):
    print(f"slot {i} committee " + " ".join(f"V{v}" for v in c))

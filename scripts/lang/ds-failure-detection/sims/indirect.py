"""How often a healthy node is wrongly reported silent: one direct ping, against asking helpers too.

Toy model: node N3 is healthy. Every message is lost with chance LOSS. A direct check needs the ping
and the ack (two messages). A check through a helper needs four: ask, ping, ack, answer.
"""
import random

LOSS = 0.10
HELPERS = 3


def ok(rng, messages):
    return all(rng.random() >= LOSS for _ in range(messages))


rng = random.Random(7)
RUNS = 1_000_000
direct_fail = both_fail = 0
for _ in range(RUNS):
    if not ok(rng, 2):
        direct_fail += 1
        if not any([ok(rng, 4) for _ in range(HELPERS)]):
            both_fail += 1

p_direct = 1 - (1 - LOSS) ** 2
p_both = p_direct * (1 - (1 - LOSS) ** 4) ** HELPERS
print(f"loss {LOSS * 100:.0f} in 100, helpers {HELPERS}")
print(f"direct only: {direct_fail / RUNS * 100:.1f} in 100 healthy checks fail (exact {p_direct * 100:.2f})")
print(f"with helpers: {both_fail / RUNS * 100:.2f} in 100 healthy checks fail (exact {p_both * 100:.2f})")
assert 18 < direct_fail / RUNS * 100 < 20
assert both_fail / RUNS * 100 < 1
assert abs(direct_fail / RUNS - p_direct) < 0.002 and abs(both_fail / RUNS - p_both) < 0.001

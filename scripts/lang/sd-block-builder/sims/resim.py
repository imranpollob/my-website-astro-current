"""Two bundles chase the same price gap: each passes alone, and the second reverts once the first is in.

A toy constant-product pool of 1000 X and 1000 Y. Elsewhere one X sells for 1.2 Y. Each bundle spends
95 Y on X and reverts unless it ends with more Y than it started with.
"""
SPEND, OUTSIDE = 95, 1.2


class Revert(Exception):
    pass


def run(pool, allow_revert=False):
    x, y = pool
    got = x * SPEND / (y + SPEND)
    gain = got * OUTSIDE - SPEND
    if gain <= 0 and not allow_revert:
        raise Revert(gain)
    return (x - got, y + SPEND), gain


start = (1000.0, 1000.0)
_, alice_alone = run(start)
_, bob_alone = run(start)
after_alice, _ = run(start)
try:
    run(after_alice)
    raise AssertionError("Bob's bundle should revert")
except Revert as err:
    bob_after = err.args[0]

assert round(alice_alone) == round(bob_alone) == 9
assert bob_after < 0
print(f"alone alice {alice_alone:.1f} bob {bob_alone:.1f}")
print(f"after_alice bob {bob_after:.1f} reverts")

"""A toy majority attack: Mallory has 60 percent of the hash power and mines a branch in secret."""
import random

SHARE = 0.6
WAIT = 3  # Bob ships after three confirmations


def race(seed):
    """Who finds each block after the common parent, until Bob has shipped and Mallory is ahead."""
    rng = random.Random(seed)
    order = ""
    while not (order.count("H") >= WAIT and order.count("M") > order.count("H")):
        order += "M" if rng.random() < SHARE else "H"
        assert len(order) < 10_000
    return order


# With more than half the power Mallory gets there every time.
runs = [race(seed) for seed in range(2000)]
# The card shows the first run where the honest chain leads at first and the race stays short and close.
seed, order = next((s, o) for s, o in enumerate(runs) if o.startswith("H") and 7 <= len(o) <= 9 and o.count("M") - o.count("H") <= 2)
print(f"share {SHARE * 100:.0f}")
print(f"runs {len(runs)} all succeed")
print(f"seed {seed} order {order}")
print(f"honest {order.count('H')} mallory {order.count('M')}")

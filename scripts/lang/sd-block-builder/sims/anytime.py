"""Keep the best block so far while bundles arrive through a 12 s slot. Averaged over 300 toy slots.

Time is the toy arrival time of each bundle, never the machine's clock.
"""
import random

from _world import bundle, portfolio, value

rng = random.Random(11)
SLOTS, N, POOLS, CAP, SLOT_S = 300, 40, 16, 30, 12
sums = [0.0] * (SLOT_S + 1)
for _ in range(SLOTS):
    arrivals = []
    for i in range(N):
        pools = rng.sample(range(POOLS), rng.randint(1, 2))
        b = bundle(f"b{i:02d}", rng.randint(1, 20), rng.randint(1, 4), pools)
        arrivals.append((rng.uniform(0, SLOT_S), b))
    best = 0
    for s in range(1, SLOT_S + 1):
        have = [b for t, b in arrivals if t <= s]
        # Never replace the block held by a poorer one.
        new = max(best, value(portfolio(have, CAP)))
        assert new >= best
        best = new
        sums[s] += best
curve = [round(x / SLOTS, 1) for x in sums]
half = SLOT_S // 2
first, second = curve[half] - curve[0], curve[SLOT_S] - curve[half]
assert first > second > 0, "diminishing returns"
print("curve " + " ".join(str(c) for c in curve))
print(f"first_half {first:.1f} second_half {second:.1f}")

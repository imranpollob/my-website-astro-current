"""Who loses more blocks to stale ones: a big pool or a small one? A toy race with a short block time.

One pool holds 30 percent of the mining power and seven hold 10 percent each.
The effect is the one the Ethereum whitepaper describes in its GHOST section.
"""
from _net import race

SHARES = [30] + [10] * 7
N = 400_000
DELAY, INTERVAL = 2.0, 4
_, found, stale = race(INTERVAL, DELAY, N, SHARES)
big = 100 * stale[0] / found[0]
small = 100 * sum(stale[1:]) / sum(found[1:])
# Share of the blocks that end up in the chain.
kept = [f - s for f, s in zip(found, stale)]
big_kept = 100 * kept[0] / sum(kept)
assert big < small
assert big_kept > 100 * found[0] / sum(found) + 0.5       # the big pool gets more than its share
print(f"interval {INTERVAL} delay {DELAY:g} blocks {N}")
print(f"big share 30 stale_percent {big:.1f} chain_percent {big_kept:.1f}")
print(f"small share 10 stale_percent {small:.1f} chain_percent {(100 - big_kept) / 7:.1f}")

"""Shorter block times, same spreading time: more blocks are wasted. A toy of ten equal mining pools.

The first three rows repeat the earlier short on forks (12.6 s delay, the 2013 Bitcoin mean), so the two
agree. The sweep then fixes a 2 second delay and shrinks the time between blocks.
"""
from _net import race

N = 200_000
for interval, want in ((600, 2), (60, 16), (15, 41)):
    stale, _, _ = race(interval, 12.6, N)
    assert round(100 * stale / (N + 1)) == want, (interval, stale)

DELAY = 2.0
rows = []
for interval in (600, 60, 12, 4, 2):
    stale, _, _ = race(interval, DELAY, N)
    share = 100 * stale / (N + 1)
    rows.append(share)
    print(f"interval {interval} delay {DELAY:g} blocks {N} stale {stale} percent {share:.1f}")
assert rows == sorted(rows) and rows[0] < 1 < rows[2]

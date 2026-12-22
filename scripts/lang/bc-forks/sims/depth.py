"""How deep do the stale branches go, in the toy race at ten minute blocks?"""
from collections import Counter

from _net import race

N = 1_000_000
stale, branches = race(600, 12.6, N)
hist = Counter(branches)
total = sum(hist.values())
print(f"blocks {N} stale {stale} branches {total}")
for d in sorted(hist):
    print(f"depth {d} count {hist[d]}")
assert max(hist) >= 2                                   # a second tie in a row does happen
assert hist[1] > 0.95 * total                           # but almost every branch is one block
assert hist[2] < hist[1] / 20

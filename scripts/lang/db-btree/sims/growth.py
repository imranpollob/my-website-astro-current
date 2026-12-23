"""Insert random hashes into a toy tree: every key is found, and it stays shallow."""
import random

from _btree import Tree

CAP = 100
rng = random.Random(7)
t = Tree(CAP)
keys = []
heights = []
for n in (100, 10_000, 200_000):
    while len(keys) < n:
        k = rng.getrandbits(64)
        keys.append(k)
        t.insert(k)
    t.check()
    h = t.height()
    heights.append(h)
    # Full pages reach (cap+1)^(h-1) * cap keys at most; half-full ones at least 2 * (cap/2+1)^(h-2) * cap/2.
    assert n <= CAP * (CAP + 1) ** (h - 1)
    assert h == 1 or n >= 2 * (CAP // 2 + 1) ** (h - 2) * (CAP // 2)
    assert all(t.find(k) and len(t.path(k)) == h for k in keys)
    print(f"{n} hashes: height {h}, leaf pages {len(t.leaves())}")
assert heights == [1, 3, 3]
fill = len(keys) / (len(t.leaves()) * CAP)
assert 0.6 < fill < 0.8
print(f"average leaf fill after random inserts: {fill:.2f}")

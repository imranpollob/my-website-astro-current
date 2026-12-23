"""Merging never changes an answer: random writes and deletes, checked against a plain dict."""
import random

from _compact import TOMB, Leveled

rng = random.Random(7)
tree = Leveled(memtable=50, base=200, file_size=50)
truth, reads = {}, 0
for i in range(120_000):
    key = rng.randrange(6_000)
    if rng.random() < 0.2:
        tree.put(key, TOMB)
        truth.pop(key, None)
    else:
        tree.put(key, i)
        truth[key] = i
    if not tree.mem:
        tree.compact()
    for _ in range(1):
        k = rng.randrange(6_000)
        assert tree.get(k)[0] == truth.get(k), "a merge changed an answer"
        reads += 1
tree.flush()
tree.compact()

# Below level 0, a key appears at most once in each level: files there never overlap.
for level in tree.levels:
    assert all(a.hi < b.lo for a, b in zip(level, level[1:]))
# The bottom level has nothing under it, so no delete marker survives there.
bottom = [level for level in tree.levels if level][-1]
assert not any(v == TOMB for f in bottom for v in f.data.values())
print("reads checked", reads, "wrong 0")
print("live keys", len(truth), "entries on disk", tree.disk_entries())
assert len(truth) <= tree.disk_entries() < 1.5 * len(truth)

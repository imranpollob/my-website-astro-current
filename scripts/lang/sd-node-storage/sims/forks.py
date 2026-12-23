"""Random forking chains: reads must match a full copy of the state per block, before and after rooting."""
import random

from _store import Store

ACCOUNTS = list(range(12))
reads = wrong_highest = roots = 0
for seed in range(300):
    rng = random.Random(seed)
    store = Store()
    start = {a: 100 for a in ACCOUNTS}
    store.add_block(0, None, start)
    copies, alive, root = {0: dict(start)}, {0}, 0
    for slot in range(1, 60):
        parent = rng.choice(sorted(alive)[-4:])  # forks near the tip
        writes = {a: rng.randrange(1000) for a in rng.sample(ACCOUNTS, 3)}
        store.add_block(slot, parent, writes)
        copies[slot] = {**copies[parent], **writes}
        alive.add(slot)
        for s in alive:
            for a in ACCOUNTS:
                assert store.read(a, s) == copies[s][a], (seed, slot, s, a)
                reads += 1
                have = store.versions[a]
                wrong_highest += have[max(x for x in have if x <= s)] != copies[s][a]
        if slot % 10 == 0:
            root = sorted(store.path(slot))[-4]  # a few blocks behind the tip
            alive = store.root(root)
            roots += 1
            rooted = set(store.path(root))
            for a, have in store.versions.items():
                assert len([s for s in have if s in rooted]) == 1  # one version at or below the root
                assert set(have) <= rooted | alive                   # nothing from a dead branch
assert wrong_highest > 0 and roots == 300 * 5
print("reads checked against full copies:", reads)
print("roots:", roots)
print("reads the highest-slot rule gets wrong:", wrong_highest)

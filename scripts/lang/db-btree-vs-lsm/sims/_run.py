"""One run of the shared workload: load 200,000 accounts under hashed keys, then blocks that each
change 1,000 of them. Every number the cards show comes from here."""
import random
from functools import lru_cache

from _engines import PAGE, BTree, LSM

ACCOUNTS, BLOCK, WARM, MEASURED = 200_000, 1000, 100, 200


@lru_cache(maxsize=None)
def run():
    rng = random.Random(7)
    keys = [rng.getrandbits(64) for _ in range(ACCOUNTS)]     # stands in for hashed addresses
    tree, lsm = BTree(), LSM()
    for i, k in enumerate(keys):
        tree.insert(k)
        lsm.put(k, i)
    order = sorted(keys)
    r = dict(accounts=ACCOUNTS, block=BLOCK, page=PAGE, height=tree.height(), leaves=len(tree.leaves()))

    # writes: warm up first, so the LSM tree's merges are in their steady rhythm
    step = 0
    for _ in range(WARM):
        for k in rng.sample(keys, BLOCK):
            step += 1
            lsm.put(k, -step)
    before = lsm.written()
    leaf = cow = 0
    hit_plain = hit_filter = miss_plain = miss_filter = l_range = b_range = 0
    samples = space = 0
    for _ in range(MEASURED):
        changed = rng.sample(keys, BLOCK)
        a, b = tree.dirty(changed)
        leaf, cow = leaf + a, cow + b
        for k in changed:
            step += 1
            lsm.put(k, -step)
        for _ in range(20):
            samples += 1
            k = rng.choice(keys)
            hit_plain += lsm.read_pages(k, False)
            hit_filter += lsm.read_pages(k, True)
            absent = rng.getrandbits(64)
            miss_plain += lsm.read_pages(absent, False)
            miss_filter += lsm.read_pages(absent, True)
            i = rng.randrange(ACCOUNTS - BLOCK // 10)
            run_of = order[i:i + 100]
            l_range += lsm.range_pages(run_of)
            b_range += tree.range_pages(run_of)
        space += lsm.disk_entries() + len(lsm.mem)
    r["btree_leaf"] = leaf / MEASURED                          # pages per block, in place
    r["btree_cow"] = cow / MEASURED                            # pages per block, copy-on-write
    r["lsm_write"] = (lsm.written() - before) / MEASURED / PAGE  # pages per block, log and merges too
    r["lsm_amp"] = (lsm.written() - before) / (MEASURED * BLOCK)
    r["hit_plain"], r["hit_filter"] = hit_plain / samples, hit_filter / samples
    r["miss_plain"], r["miss_filter"] = miss_plain / samples, miss_filter / samples
    r["b_range"], r["l_range"] = b_range / samples, l_range / samples
    r["b_full"] = ACCOUNTS / (r["leaves"] * PAGE)              # how full the leaf pages are
    r["l_space"] = space / MEASURED / ACCOUNTS                 # entries on disk per live entry

    # the same number of changes to neighbouring keys
    near = []
    for _ in range(MEASURED):
        i = rng.randrange(ACCOUNTS - BLOCK)
        near.append(tree.dirty(order[i:i + BLOCK])[0])
    r["near_leaf"] = sum(near) / MEASURED

    # one change, one walk
    r["one_leaf"], r["one_cow"] = tree.dirty([keys[0]])

    # how many of the rewritten leaves hold a single change
    hits = {}
    for k in rng.sample(keys, BLOCK):
        leaf_id = id(tree.path(k)[-1])
        hits[leaf_id] = hits.get(leaf_id, 0) + 1
    r["single"] = sum(1 for n in hits.values() if n == 1) / len(hits)

    # Alice: an account several files could hold, whose filters rule out all but the right one.
    # Take the moment when one new file waits on top of the three levels.
    while len(lsm.l0) != 1:
        for k in rng.sample(keys, BLOCK):
            step += 1
            lsm.put(k, -step)
    for k in keys:
        files = lsm.candidates(k)
        if k not in lsm.mem and len(files) == 4 and k in files[-1].data \
                and not any(k in f.data or f.maybe(k) for f in files[:-1]):
            assert files[-1].maybe(k)
            r["alice_files"] = len(files)
            r["alice_plain"], r["alice_filter"] = lsm.read_pages(k, False), lsm.read_pages(k, True)
            break
    return r

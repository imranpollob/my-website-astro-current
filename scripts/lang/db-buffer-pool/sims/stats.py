"""The toy node behind the numbers on the cards. All sizes and costs are made up.

10,000 pages of state on disk, a buffer pool of 1,000 pages, 500 hot pages (popular contracts) that get
nine reads in ten. A block reads 200 pages. A read from memory costs 1 microsecond, one from disk 100.
"""
import random

from _pool import Pool

PAGES, POOL, HOT, HOT_SHARE, READS = 10_000, 1_000, 500, 0.9, 200
HIT_US, MISS_US = 1, 100
RING = 32
SEED = 7


def block(rng):
    return [rng.randrange(HOT) if rng.random() < HOT_SHARE else HOT + rng.randrange(PAGES - HOT) for _ in range(READS)]


def blocks(n, seed=SEED):
    rng = random.Random(seed)
    return [block(rng) for _ in range(n)]


def run_block(pool, reads):
    """Return (hit share, milliseconds)."""
    h0 = pool.hits
    for p in reads:
        pool.access(p)
    hits = pool.hits - h0
    return hits / len(reads), (hits * HIT_US + (len(reads) - hits) * MISS_US) / 1000


def cold(n, pool_size=POOL, preload=()):
    """Per-block (hit share, ms) from an empty pool, optionally after reloading a list of pages."""
    pool = Pool(pool_size)
    for p in preload:
        pool.access(p)
    return [run_block(pool, b) for b in blocks(n)], pool


def steady(pool_size, warm=300, measure=300):
    pool = Pool(pool_size)
    all_blocks = blocks(warm + measure)
    for b in all_blocks[:warm]:
        run_block(pool, b)
    got = [run_block(pool, b) for b in all_blocks[warm:]]
    share = sum(s for s, _ in got) / len(got)
    ms = sum(m for _, m in got) / len(got)
    return share, ms


SIZES = [250, 500, 1000, 2000]


def sweep():
    return {s: steady(s) for s in SIZES}


def warm_pool():
    pool = Pool(POOL)
    for b in blocks(300):
        run_block(pool, b)
    return pool


def scan_effect():
    """Next block's hit share before a full scan, after it with plain LRU, and after it with a ring."""
    nxt = blocks(1, seed=99)[0]
    before = run_block(warm_pool(), nxt)
    p = warm_pool()
    for page in range(PAGES):
        p.access(page)
    plain = run_block(p, nxt)
    p = warm_pool()
    hot_before = sum(1 for x in p.pages if x < HOT)
    p.ring_scan(range(PAGES), RING)
    hot_after = sum(1 for x in p.pages if x < HOT)
    ring = run_block(p, nxt)
    return dict(before=before, plain=plain, ring=ring, hot_before=hot_before, hot_after=hot_after)


def hot_and_old(n=300):
    """In a warm pool, the hit share of reads to hot pages and to the others."""
    pool = warm_pool()
    got = {True: [0, 0], False: [0, 0]}
    for b in blocks(n, seed=123):
        for p in b:
            hit, _, _ = pool.access(p)
            got[p < HOT][0] += hit
            got[p < HOT][1] += 1
    return got[True][0] / got[True][1], got[False][0] / got[False][1]


def prewarm():
    """Reload the pages the pool held before the reboot, then run the first block."""
    saved = list(warm_pool().pages)
    with_it, _ = cold(1, preload=saved)
    return with_it[0], len(saved) * MISS_US / 1000


def fill_after(n):
    """How much of the desk holds a page after n blocks from cold."""
    _, pool = cold(n)
    return len(pool.pages) / pool.slots


def ring_victims(count=2):
    """The pages a scan's ring takes first: the least recently used in a warm pool."""
    return list(warm_pool().pages)[:count]


def main():
    run, _ = cold(30)
    share = [round(s * 100) for s, _ in run]
    ms = [m for _, m in run]
    warm_share, warm_ms = steady(POOL)
    print("cold hit share by block 1, 5, 10, 20, 30:", [share[i - 1] for i in (1, 5, 10, 20, 30)])
    print("cold ms by block 1, 5, 10, 20, 30:", [round(ms[i - 1], 1) for i in (1, 5, 10, 20, 30)])
    print("warm hit share %.0f%%, warm ms %.1f" % (warm_share * 100, warm_ms))
    assert (share[0], share[4], share[19]) == (14, 76, 90)                # spoken on the cards
    assert (round(ms[0]), round(ms[4]), round(ms[19], 1), round(warm_ms)) == (17, 5, 2.2, 2)
    print("desk filled after block 1, 5, 20: %.0f%%, %.0f%%, %.0f%%" % tuple(fill_after(n) * 100 for n in (1, 5, 20)))
    print("first ring victims are cold pages:", ring_victims())
    assert all(p >= HOT for p in ring_victims())
    assert ms[0] > 6 * warm_ms and ms[0] > ms[4] > ms[9] and abs(ms[19] - warm_ms) < 0.5
    assert all(s <= warm_share * 100 + 4 for s in share)

    hot, old = hot_and_old()
    print("warm: hot pages hit %.0f%%, other pages hit %.0f%%" % (hot * 100, old * 100))
    assert round(hot * 100) == 100 and round(old * 100) == 5

    sw = sweep()
    for s in SIZES:
        print("pool %5d pages: hit share %.1f%%, %.1f ms a block" % (s, sw[s][0] * 100, sw[s][1]))
    shares = [sw[s][0] for s in SIZES]
    assert shares == sorted(shares)
    assert [round(x * 100) for x in shares] == [39, 73, 91, 92]          # spoken on the desk-size card

    e = scan_effect()
    print("next block hit share: before scan %.0f%%, after plain LRU scan %.0f%%, after ring scan %.0f%%"
          % (e["before"][0] * 100, e["plain"][0] * 100, e["ring"][0] * 100))
    print("hot pages on the desk: %d before the ring scan, %d after" % (e["hot_before"], e["hot_after"]))
    assert [round(e[k][0] * 100) for k in ("before", "plain", "ring")] == [90, 16, 90]
    assert e["hot_after"] == e["hot_before"] == HOT

    first, cost = prewarm()
    print("prewarmed first block: hit share %.0f%%, %.1f ms; reload reads cost %.0f ms first" % (first[0] * 100, first[1], cost))
    assert abs(first[0] - warm_share) < 0.05 and abs(first[1] - warm_ms) < 0.8 and cost == 100


if __name__ == "__main__":
    main()

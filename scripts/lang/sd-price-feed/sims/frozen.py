"""A market that climbs one dollar a second while links hang. A hung source keeps its last price.
Without a timeout the median freezes with the dead majority; with a timeout on our own clock the dead
ones drop out, and below the minimum the feed says stale."""
from _facts import MIN_SOURCES, TIMEOUT_S, median, money, near

NAMES = "ABCDE"
LAST = {"E": 1, "D": 2, "C": 3}        # last second each hung source sends anything


def truth(t):
    return 10000 + 100 * t


def held(k, t):
    return truth(min(t, LAST.get(k, t)))


rows = []
for t in range(8):
    everyone = median([held(k, t) for k in NAMES])
    fresh = [k for k in NAMES if t - LAST.get(k, t) < TIMEOUT_S]
    timed = median([held(k, t) for k in fresh]) if len(fresh) >= MIN_SOURCES else None
    rows.append((t, truth(t), everyone, len(fresh), timed))
    print(f"t {t} true {money(truth(t))} no-timeout median {money(everyone)} fresh {len(fresh)} "
          f"with-timeout {money(timed) if timed else 'stale'}")

# one hung source: the median barely notices
assert rows[1][2] == truth(1)
# three hung: the median stops while the market goes on
assert rows[7][2] == held("C", 7) == 10300 and rows[7][1] == 10700
# and an outlier filter around that frozen median throws out the two live sources
q = [(held(k, 7), 1) for k in NAMES]
kept = near(q)
assert all(p != truth(7) for p, _ in kept)
# the filter does not catch a source at the moment it hangs: its price is still within one percent
assert len(near([(held(k, 1), 1) for k in NAMES])) == 5
# with the timeout: E, D, C drop at 4, 5, 6 and at 6 only two are left
assert [r[3] for r in rows] == [5, 5, 5, 5, 4, 3, 2, 2]
assert rows[6][4] is None and rows[5][4] is not None
print(f"filter at t 7 keeps {len(kept)} of 5, none live")

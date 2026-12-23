"""Statistics taken before the backfill make the planner read the whole table."""
import _toy as t

price, rows = t.prices(), t.transfers()


def alice(r):
    return r[0] == "Alice"


old = rows[: t.OLD_ROWS]
share = t.analyze(old, "Alice")
assert len(old) == 200 and share == 0.10

stale = t.estimate(share, len(rows))
assert stale == 20_000
believed = {p: t.cost(p, stale) for p in t.PLANS}
picked = t.choose(stale)
assert picked == t.SCAN and believed[t.LOOP] > 30 * believed[t.SCAN]

true = {p: t.run(p, rows, price, alice)[1] for p in t.PLANS}
ratio = true[picked] / true[t.LOOP]
assert true[picked] > true[t.LOOP] and 29 < ratio < 31

refreshed = t.estimate(t.analyze(rows, "Alice"), len(rows))
assert refreshed == 20 and t.choose(refreshed) == t.LOOP

print("share before the backfill", share, "stale estimate", stale, "real rows 20")
for p in t.PLANS:
    print(f"believed {p:16} {believed[p]:>11,.0f}   real {true[p]:>9,.1f}")
print("stale picks:", picked, f"real work {ratio:.1f} times the loop")
print("after refresh: estimate", refreshed, "picks:", t.choose(refreshed))

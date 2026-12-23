"""Alice's swap of 100 gold: the quote, the minimum, and the check inside one transaction."""
from _pools import UNIT, DIRECT, best_route, near, routes

TRADE = 100 * UNIT
TOLERANCE_BPS = 50             # half a percent, a made up setting for the example
score, quote, share, chosen = best_route(TRADE)
minimum = quote * (10_000 - TOLERANCE_BPS) // 10_000
print("quote", near(quote))
print("after gas", near(score))
for n in (2, 1):
    names = list(DIRECT)[:n]
    sub = best_route(TRADE, [r for r in routes(detour=False) if r.name in names])
    print("using", n, "pools after gas", near(sub[0]))
print("tolerance percent", TOLERANCE_BPS / 100)
print("minimum", near(minimum))
for r in chosen:
    print("leg", r.name, share[r.name] // UNIT, "out", near(r.out(share[r.name])))
assert near(quote) == "94.97" and near(minimum) == "94.49"

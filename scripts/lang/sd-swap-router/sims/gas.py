"""The detour through copper, and how many pools are worth using at three trade sizes."""
from _pools import UNIT, GAS, DIRECT, DETOUR, Route, routes, best_route, net, near

print("gas per pool", near(GAS))
SMALL = 5 * UNIT
print("small trade", SMALL // UNIT)
direct = Route("big", [DIRECT["big"]])
detour = Route("copper", DETOUR)
for r in (direct, detour):
    gross = r.out(SMALL)
    print("small", r.name, "out", near(gross), "hops", len(r.pools), "after gas", near(net([r], gross)))
assert detour.out(SMALL) > direct.out(SMALL)                        # wins on price
assert net([detour], detour.out(SMALL)) < net([direct], direct.out(SMALL))   # loses after gas
assert best_route(SMALL, step=UNIT // 4)[3][0].name == "big"

for size in (5, 50, 100):
    score, gross, share, chosen = best_route(size * UNIT, step=max(UNIT // 4, size * UNIT // 100))
    used = [r.name for r in chosen]
    print("size", size, "pools", len(used), "shares", " ".join(f"{share[n] / UNIT:g}" for n in used),
          "out", near(gross), "after gas", near(score))
    assert "copper" not in used and len(used) == {5: 1, 50: 2, 100: 3}[size]

# for the 100 trade, adding the copper path brings less silver than its two hops of gas cost
with_copper = best_route(100 * UNIT)
without = best_route(100 * UNIT, routes(detour=False))
assert with_copper[0] == without[0]
print("copper left out of the big trade")

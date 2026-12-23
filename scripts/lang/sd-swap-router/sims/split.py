"""One big trade of 100 gold: each pool alone, the best split, and the slice by slice method."""
from _pools import UNIT, DIRECT, amount_out, routes, slices, near

TRADE = 100 * UNIT
names = list(DIRECT)
print("trade", TRADE // UNIT)
for n, (rin, rout) in DIRECT.items():
    print("pool", n, rin // UNIT, rout // UNIT, "out", near(amount_out(TRADE, rin, rout)))

big_in, big_out = DIRECT["big"]
got = amount_out(TRADE, big_in, big_out)
after_in, after_out = big_in + TRADE, big_out - got
assert after_in * after_out >= big_in * big_out           # the product never goes down
print("after", after_in // UNIT, near(after_out), "product", round(after_in * after_out / UNIT ** 2))
fair = amount_out(UNIT // 1000, big_in, big_out) * 100_000   # the rate for a tiny trade
print("at the starting rate", near(fair, 1))
assert near(fair, 1) == "99.7"

# brute force: every whole number split of 100 across three pools
best = None
for a in range(101):
    for b in range(101 - a):
        parts = (a, b, 100 - a - b)
        total = sum(amount_out(p * UNIT, *DIRECT[n]) if p else 0 for n, p in zip(names, parts))
        if best is None or total > best[0]:
            best = (total, parts)
print("best split", *best[1], "out", near(best[0]))
assert best[1] == (50, 30, 20)
for n, p in zip(names, best[1]):
    print("leg", n, p, near(amount_out(p * UNIT, *DIRECT[n])))

share, gross = slices(routes(detour=False), TRADE)
assert tuple(share[n] // UNIT for n in names) == best[1] and gross == best[0]
single = max(amount_out(TRADE, *p) for p in DIRECT.values())
assert gross > single
print("slices give the same split")
print("extra over the best single pool", near(gross - single))

# each 20 gold put into the big pool buys less silver than the 20 before
prev, gains = 0, []
for k in range(1, 6):
    total = amount_out(20 * k * UNIT, big_in, big_out)
    gains.append(total - prev)
    prev = total
assert gains == sorted(gains, reverse=True)
print("big pool, each 20 gold", " ".join(near(v) for v in gains))

# the same method with ten slices of 10 gold, in the order they are handed out
pools = routes(detour=False)
have = {r.name: 0 for r in pools}
order = []
for _ in range(10):
    best_pool = max(pools, key=lambda r: r.out(have[r.name] + 10 * UNIT) - r.out(have[r.name]))
    have[best_pool.name] += 10 * UNIT
    order.append(best_pool.name)
assert [order.count(n) for n in names] == [5, 3, 2]
print("ten slices", " ".join(order))

# what each pool holds after its share of the 100 gold
for n, p in zip(names, best[1]):
    rin, rout = DIRECT[n]
    got = amount_out(p * UNIT, rin, rout)
    print("after split", n, rin // UNIT + p, near(rout - got))
print("slice gold", 10, "and each bar gold", 20)

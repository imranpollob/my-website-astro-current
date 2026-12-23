"""One wild price among five: average, median and volume weighted price (card numbers), then many
random seconds with spikes to check that the order between them is not an accident."""
import random

from datetime import datetime

from _facts import BEFORE_CENTS, CALM, FANOUT_SKIPPED, FANOUT_TIME, SHAPE_DATE, SHAPE_MS, VOLUMES, mean, median, money, near, vwap

SNAP = {"A": 9998, "B": 10003, "C": 10000, "D": 15000, "E": 9999}   # D is half again too high
quotes = [(SNAP[k], VOLUMES[k]) for k in SNAP]
avg, med = mean(list(SNAP.values())), median(list(SNAP.values()))
raw, filtered = vwap(quotes), vwap(near(quotes))
assert avg == 11000 and med == 10000
assert round(raw) == 11500 and abs(filtered - 10000) < 1
assert len(near(quotes)) == 4 and (15000, VOLUMES["D"]) not in near(quotes)
print("snapshot " + " ".join(f"{k} {money(v)}" for k, v in SNAP.items()))
print(f"average {money(avg)}")
print(f"median {money(med)}")
print(f"volume weighted {money(raw)}")
print(f"filtered volume weighted {money(filtered)}")

# 10,000 seconds, noise of a few cents, and in one second out of fifty one source is 20 to 60 percent off
rng = random.Random(7)
worst = {"average": 0, "median": 0, "volume weighted": 0, "filtered volume weighted": 0}
for _ in range(10_000):
    true = 10000
    q = {k: true + rng.randint(-5, 5) for k in VOLUMES}
    if rng.random() < 0.02:
        q[rng.choice(sorted(q))] = int(true * (1 + rng.choice([-1, 1]) * rng.uniform(0.2, 0.6)))
    qs = [(q[k], VOLUMES[k]) for k in q]
    for name, value in (("average", mean(list(q.values()))), ("median", median(list(q.values()))),
                        ("volume weighted", vwap(qs)), ("filtered volume weighted", vwap(near(qs)))):
        worst[name] = max(worst[name], abs(value - true))
assert worst["median"] <= 5 and worst["filtered volume weighted"] <= 5
assert worst["average"] > 1000 and worst["volume weighted"] > 1000
for name, v in worst.items():
    print(f"worst error {name} {money(v)}")

# normalise: a price quoted in a token that is not a dollar (toy rate)
USDT_CENTS = 99.9                      # one USDT buys 99.9 cents, made up
quoted = 10010                          # 100.10 USDT
dollars = quoted * USDT_CENTS / 100
assert round(dollars) == 10000
print(f"quoted {money(quoted)} usdt at {USDT_CENTS / 100:.3f} is {money(round(dollars))} dollars")

# the toy values drawn on figures
calm_avg = mean(list(CALM.values()))
assert round(calm_avg) == 10000
assert datetime.fromisoformat(SHAPE_DATE).timestamp() * 1000 == SHAPE_MS
print("calm " + " ".join(f"{k} {money(v)}" for k, v in CALM.items()))
print(f"calm average {money(round(calm_avg))}")
print(f"before {money(BEFORE_CENTS)}")
print(f"skipped {money(FANOUT_SKIPPED[0])} {money(FANOUT_SKIPPED[1])} newest at {FANOUT_TIME}")
print(f"instant {SHAPE_DATE} is {SHAPE_MS} ms")

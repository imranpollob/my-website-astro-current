"""Stale load numbers: 20 equal servers, queue lengths refreshed only every 40 requests.

Least loaded picks the one server that looked emptiest in the snapshot, so a whole batch lands on it.
Two choices picks two random servers and takes the lighter of the two, using the same stale numbers.
Toy model: mean service 10 ms, 20 servers, 80 percent load.
"""
import random
from _toy import Fleet, make_requests, p99, mean

NSRV, REFRESH = 20, 40
RATE = 0.8 * NSRV / 10.0          # per ms


def run(policy):
    reqs = make_requests(40000, RATE, seed=7)
    f = Fleet([10.0] * NSRV)
    rng = random.Random(11)
    lat, view, worst = [], [0] * NSRV, 0
    for k, (t, base) in enumerate(reqs):
        if k % REFRESH == 0:
            view = [f.active(j, t) for j in range(NSRV)]
        if policy == "least loaded":
            m = min(view)
            i = rng.choice([j for j in range(NSRV) if view[j] == m])
        else:
            a, b = rng.sample(range(NSRV), 2)
            i = a if view[a] <= view[b] else b
        lat.append(f.send(i, t, base))
        worst = max(worst, f.active(i, t))
    return p99(lat), mean(lat), worst


r = {p: run(p) for p in ["least loaded", "two choices"]}
for p, (a, b, w) in r.items():
    print(f"{p}: p99 {a:.0f} ms, mean {b:.0f} ms, longest queue {w}")
assert r["two choices"][0] * 2 < r["least loaded"][0]
assert r["two choices"][1] * 1.5 < r["least loaded"][1]
assert r["two choices"][2] * 4 <= r["least loaded"][2]      # a quarter as long

# A worked batch for the picture: five servers, numbers a little old, five requests arrive before the next refresh.
view = [2, 3, 1, 4, 3]
now = list(view)
for _ in range(5):                      # always the emptiest, judged by the old numbers: all five go to the same copy
    now[min(range(5), key=lambda j: (view[j], j))] += 1
print("emptiest batch", view, "->", now)
assert now == [2, 3, 6, 4, 3]
now2 = list(view)
for a, b in [(0, 4), (2, 1), (3, 1), (4, 2), (0, 3)]:      # two choices: pairs rolled by hand, lighter by the old numbers
    now2[a if view[a] <= view[b] else b] += 1
print("two choices batch", view, "->", now2)
assert now2 == [4, 4, 3, 4, 3] and max(now2) < max(now)
print("ok")

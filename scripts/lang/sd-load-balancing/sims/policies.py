"""Four servers, one five times slower. Round robin, least connections and two choices, same requests.

Toy model: fast server mean service time 10 ms (it can do 100 a second), slow server 50 ms (20 a second).
Total capacity 320 a second; the load is 240 a second, three quarters of it.
"""
import random
from _toy import Fleet, make_requests, p99, mean

MEANS = [10.0, 10.0, 10.0, 50.0]
RATE = 0.24                       # requests per ms = 240 a second
N = 12000                         # about 50 seconds of traffic
SNAP = 5000.0                     # ms: when we read the queues


def run(policy):
    reqs = make_requests(N, RATE, seed=7)
    f = Fleet(MEANS)
    rng = random.Random(11)
    lat, share, snap = [], [0, 0, 0, 0], None
    for k, (t, base) in enumerate(reqs):
        if policy == "round robin":
            i = k % 4
        elif policy == "random":
            i = rng.randrange(4)
        elif policy == "least connections":
            act = [f.active(j, t) for j in range(4)]
            m = min(act)
            i = rng.choice([j for j in range(4) if act[j] == m])
        elif policy == "two choices":
            a, b = rng.sample(range(4), 2)
            i = a if f.active(a, t) <= f.active(b, t) else b
        share[i] += 1
        lat.append(f.send(i, t, base))
        if snap is None and t >= SNAP:
            snap = [f.active(j, t) for j in range(4)]
    return lat, share, snap


res = {}
for name in ["round robin", "random", "least connections", "two choices"]:
    lat, share, snap = run(name)
    res[name] = (p99(lat), mean(lat), share, snap)
    print(f"{name}: p99 {p99(lat):.0f} ms, mean {mean(lat):.0f} ms, share {share}, queues at 5 s {snap}")

rr, lc, p2 = res["round robin"], res["least connections"], res["two choices"]
# Round robin sends a quarter to the slow server, which can do only a tenth of the capacity.
assert rr[2] == [3000, 3000, 3000, 3000]
assert 0.25 * RATE * 1000 == 60 and 1000 / MEANS[3] == 20          # 60 a second offered, 20 a second possible
# Its queue grows without end, the others stay short.
assert rr[3][3] > 100 and max(rr[3][:3]) < 10, rr[3]
# Least connections and two choices both avoid it.
assert lc[0] * 20 < rr[0] and p2[0] * 20 < rr[0], (rr[0], lc[0], p2[0])
assert max(lc[3]) <= 10 and max(p2[3]) <= 10, (lc[3], p2[3])
assert lc[2][3] < 1500 and p2[2][3] < 1500                          # the slow server gets far less than a quarter
assert res["random"][0] > 20 * lc[0]                                 # random is no better than round robin here
assert 90_000 < rr[0] < 100_000 and 150 < lc[0] < 250, (rr[0], lc[0])      # "almost one hundred seconds" and "about two hundred milliseconds"
assert lc[2][3] * 10 < N and p2[2][3] * 10 < N                        # under a tenth of the requests
assert rr[3][3] == 225
print("ok")

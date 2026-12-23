"""Toy model: the leader crashes at a random moment. How many confirmed writes are gone?

Writes arrive at random, 20 a second on average. Each reaches a follower after about the lag.
Asynchronous: the client hears "done" when the leader has saved the write.
Synchronous: "done" comes only after the named follower, S2, has saved it too, one round trip later.
"""
import random

from _replica import Replica, arrivals, most_caught_up

RATE, SPAN, RUNS, RTT = 20, 60.0, 2000, 0.002


def writes(rng):
    t, out = 0.0, []
    while t < SPAN:
        t += rng.expovariate(RATE)
        out.append(t)
    return out


def one_run(lag2, lag3, rng):
    w = writes(rng)
    a2, a3 = arrivals(w, lag2, 0.05, rng), arrivals(w, lag3, 0.05, rng)
    crash = rng.uniform(20.0, 50.0)
    has2 = sum(t <= crash for t in a2)
    has3 = sum(t <= crash for t in a3)
    async_done = sum(t <= crash for t in w)
    done = [a + RTT / 2 for a in a2]                   # "done" waits for S2's answer
    assert all(d - t >= RTT for t, d in zip(w, done)), "a sync write takes at least a round trip"
    sync_done = sum(d <= crash for d in done)
    pick = most_caught_up([Replica("S2", [0] * has2), Replica("S3", [0] * has3)])
    lost_pick = max(0, async_done - len(pick.log))
    assert lost_pick <= max(0, async_done - has2) and lost_pick <= max(0, async_done - has3)
    return (max(0, async_done - has2), max(0, async_done - has3),
            max(0, sync_done - has2), max(0, sync_done - has3))


rng = random.Random(7)
print(f"toy load: {RATE} writes a second")
means = {}
for lag in (0.1, 1.0, 5.0):
    rows = [one_run(lag, lag, rng) for _ in range(RUNS)]
    means[lag] = sum(r[0] for r in rows) / RUNS
    print(f"async, lag {lag:g} s: {means[lag]:.0f} confirmed writes lost per crash")
assert 1.5 < means[0.1] < 2.5 and 18 < means[1.0] < 22 and 90 < means[5.0] < 110

rows = [one_run(0.01, 1.0, rng) for _ in range(RUNS)]
assert all(r[2] == 0 for r in rows), "sync, promote S2: nothing confirmed is lost"
other = sum(r[3] for r in rows) / RUNS
assert other > 10
print("sync on S2, promote S2: lost 0 in every run")
print(f"sync on S2, promote S3 (1 s behind): lost {other:.0f} on average")

# Two asynchronous followers: promoting the one that got further never loses more.
rows = [one_run(rng.uniform(0.1, 2.0), rng.uniform(0.1, 2.0), rng) for _ in range(RUNS)]
best = sum(min(r[0], r[1]) for r in rows) / RUNS
first = sum(r[0] for r in rows) / RUNS
assert best < first
print("promoting the most caught up follower loses fewer than always promoting S2")

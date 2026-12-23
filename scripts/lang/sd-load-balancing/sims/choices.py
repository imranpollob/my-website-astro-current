"""The supermarket model of Mitzenmacher (2001): n equal servers, each request looks at d servers and joins the shortest.

Toy run: 100 servers, mean service 1, arrivals 0.9 per server per unit. d = 1 is plain random.
The paper's limit for large n: expected time = sum over i >= 1 of lambda to the power (d^i - d)/(d - 1), for d >= 2.
"""
import heapq
import random

N, LAM, T_END, WARM = 100, 0.9, 3000.0, 300.0


def theory(d):
    if d == 1:
        return 1 / (1 - LAM)
    return sum(LAM ** ((d ** i - d) / (d - 1)) for i in range(1, 40))


def sim(d, seed=7):
    rng = random.Random(seed)
    q = [0] * N                     # jobs at each server (including the one in service)
    ev = []                         # departures (time, server)
    t, times, waiting = 0.0, [], [[] for _ in range(N)]
    nxt = rng.expovariate(LAM * N)
    while t < T_END:
        if ev and ev[0][0] < nxt:
            t, s = heapq.heappop(ev)
            arrived = waiting[s].pop(0)
            q[s] -= 1
            if arrived >= WARM:
                times.append(t - arrived)
            if q[s]:
                heapq.heappush(ev, (t + rng.expovariate(1.0), s))
        else:
            t = nxt
            nxt = t + rng.expovariate(LAM * N)
            cand = rng.sample(range(N), d) if d < N else list(range(N))
            s = min(cand, key=lambda j: (q[j], j))
            waiting[s].append(t)
            q[s] += 1
            if q[s] == 1:
                heapq.heappush(ev, (t + rng.expovariate(1.0), s))
    return sum(times) / len(times)


out = {}
for d in [1, 2, 3, 100]:
    out[d] = sim(d)
    th = f"{theory(d):.2f}" if d < 100 else "-"
    print(f"d {d}: mean time {out[d]:.2f} (limit {th})")
# The paper's claims: two choices is an exponential improvement over one, a third choice is only a constant factor.
assert abs(theory(1) - 10.0) < 1e-9
assert abs(out[1] - theory(1)) < 1.5, out[1]
assert abs(out[2] - theory(2)) < 0.4, (out[2], theory(2))
assert abs(out[3] - theory(3)) < 0.3, (out[3], theory(3))
assert out[1] > 3 * out[2]                       # two choices: several times better than one
assert out[2] / out[3] < out[1] / out[2]         # three choices: a smaller step than the jump from one to two
gap = (out[1] - out[2]) / (out[1] - out[100])
print(f"two choices closes {gap:.0%} of the gap between random and looking at all")
assert gap > 0.8 and out[100] < out[3]            # looking at everything is best, but two choices gets most of the way
print("ok")

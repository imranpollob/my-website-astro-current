"""A hot key expires. Toy model: 1000 requests a second ask for it; the database needs 100 ms to answer."""
import random
RATE, FETCH_MS = 1000, 100
rng = random.Random(7)
t, arrivals = 0.0, []
while t < 1000:                                 # arrival times in ms, Poisson
    t += rng.expovariate(RATE / 1000)
    arrivals.append(t)
first = arrivals[0]
window = [a for a in arrivals if a < first + FETCH_MS]
naive = len(window)                             # each one finds the key missing, so each one fetches
coalesced = 1                                   # one fetch, the rest wait for its answer
waits = [first + FETCH_MS - a for a in window]
print(f"requests in the fetch window {len(window)}")
print(f"database fetches without coalescing {naive}")
print(f"database fetches with coalescing {coalesced}")
print(f"longest wait {max(waits):.0f} ms")
assert 70 < naive < 140 and coalesced == 1 and max(waits) <= FETCH_MS

# many keys written together with the same ttl expire together
from _herd import KEYS, expiry_counts
def peak(jitter):
    per = expiry_counts(jitter)
    return max(per.values()), len(per), sum(per.values())
p0, s0, n0 = peak(0)
p1, s1, n1 = peak(0.10)
p2, s2, n2 = peak(0.25)
print(f"same ttl: peak misses a second {p0} over {s0} seconds")
print(f"ten percent jitter: peak misses a second {p1} over {s1} seconds")
print(f"twenty five percent jitter: peak misses a second {p2} over {s2} seconds")
assert (p0, s0) == (KEYS, 1) and n0 == n1 == n2 == KEYS
assert p0 > p1 > p2 and p1 < KEYS / 5

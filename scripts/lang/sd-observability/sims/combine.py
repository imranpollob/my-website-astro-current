"""Two copies of a service, each reporting a p99. Averaging the two is not the p99. Made-up numbers."""
import random

from _stats import percentile


def times(n, slow, rng):
    out = [rng.randint(12, 28) for _ in range(n - slow)] + [2000] * slow
    rng.shuffle(out)
    return out


rng = random.Random(7)
QUIET = times(1000, 0, rng)                         # a fast copy with little traffic
BUSY = times(9000, 180, rng)                        # a busy copy, 2% of its requests take 2 s
P99_QUIET, P99_BUSY = percentile(QUIET, 99), percentile(BUSY, 99)
AVERAGED = (P99_QUIET + P99_BUSY) / 2
TRUE = percentile(QUIET + BUSY, 99)

# the same answer from added-up bucket counts, which is what to do instead
EDGES = (10, 30, 100, 300, 1000, 3000)


def buckets(values):
    return [sum(lo < v <= hi for v in values) for lo, hi in zip((0,) + EDGES, EDGES)]


SUMMED = [a + b for a, b in zip(buckets(QUIET), buckets(BUSY))]
running, BUCKET = 0, None
for edge, count in zip(EDGES, SUMMED):
    running += count
    if BUCKET is None and running >= 9900:
        BUCKET = edge

assert P99_QUIET == 28 and P99_BUSY == 2000 and AVERAGED == 1014 and TRUE == 2000
assert sum(SUMMED) == 10_000 and BUCKET == 3000     # the p99 is in the 1 to 3 second bucket
assert not any(t == round(AVERAGED) for t in QUIET + BUSY)                 # no user saw that number

if __name__ == "__main__":
    print(f"quiet copy: 1000 requests, p99 {P99_QUIET} ms")
    print(f"busy copy: 9000 requests, p99 {P99_BUSY} ms")
    print(f"average of the two p99s: {AVERAGED:g} ms")
    print(f"p99 of all 10000 requests: {TRUE} ms")
    print("buckets " + " ".join(f"<={e}:{c}" for e, c in zip(EDGES, SUMMED)))

"""One healthy server, many calls, three timeouts. Toy model with made-up delays.

Round trips are log-normal (median 80 ms, sigma 0.9) and one call in 2000 loses its reply.
"""
import math
import random

rng = random.Random(7)
CALLS, MEDIAN, SIGMA, LOSS = 100_000, 80.0, 0.9, 0.0005
times = [math.inf if rng.random() < LOSS else MEDIAN * math.exp(SIGMA * rng.gauss(0, 1)) for _ in range(CALLS)]
TIMEOUTS = [100, 500, 2000]
wrong = {t: sum(x > t for x in times) / CALLS for t in TIMEOUTS}
print(f"calls {CALLS}")
for t in TIMEOUTS:
    print(f"timeout {t} ms: gives up on {100 * wrong[t]:.2f} in 100 healthy calls; a dead server costs {t} ms")

# A target of one false timeout in a thousand: the wait that all but 1 in 1000 replies beat.
ordered = sorted(times)
p999 = ordered[math.ceil(0.999 * CALLS) - 1]
print(f"p99.9 {p999:.0f} ms")
print(f"healthy calls given up at p99.9: {sum(x > p999 for x in times)} of {CALLS}")

assert wrong[100] > wrong[500] > wrong[2000] > 0
assert 38 <= 100 * wrong[100] <= 42                          # "about forty in a hundred"
assert 1.5 <= 100 * wrong[500] <= 2.5                        # "about two"
assert 100 * wrong[2000] < 0.1                               # "fewer than one in a thousand"
assert 1550 <= p999 < 1650                                   # "about one point six seconds"
assert sum(x > p999 for x in times) <= CALLS // 1000
# The shape of the replies, for the figure: how many land in each 50 ms step up to 2 s.
bins = [0] * 40
for x in times:
    if x < 2000:
        bins[int(x // 50)] += 1
print("bins " + ",".join(map(str, bins)))

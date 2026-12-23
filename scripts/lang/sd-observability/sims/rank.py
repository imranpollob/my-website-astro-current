"""A hundred request times: ninety eight at 20 ms and two at 2 s. Made-up numbers."""
from _stats import mean, percentile

FAST_MS, SLOW_MS, SLOW = 20, 2000, 2
TIMES = [FAST_MS] * (100 - SLOW) + [SLOW_MS] * SLOW
AVG, P50, P99 = mean(TIMES), percentile(TIMES, 50), percentile(TIMES, 99)

assert len(TIMES) == 100 and AVG == 59.6 and P50 == FAST_MS and P99 == SLOW_MS
assert sum(t > P99 for t in TIMES) <= 1          # at most one in a hundred is slower than p99
assert sum(t == SLOW_MS for t in TIMES) == 2     # two users waited two seconds

if __name__ == "__main__":
    print(f"100 requests: {100 - SLOW} take {FAST_MS} ms, {SLOW} take {SLOW_MS} ms")
    print(f"average {AVG} ms, p50 {P50} ms, p99 {P99} ms")

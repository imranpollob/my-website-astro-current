"""The token bucket: a burst, a steady stream, and the answer to a refused request."""
import random

from _limit import TokenBucket

BURST, RATE = 10, 2
print(f"bucket size {BURST} drip {RATE} a second")

# A quiet client, then fifteen requests at once, then three a second later.
b = TokenBucket(BURST, RATE)
first = [b.allow(0) for _ in range(15)]
print(f"at 0s: sent {len(first)} passed {sum(first)} refused {len(first) - sum(first)}")
assert sum(first) == 10 and len(first) - sum(first) == 5 and b.tokens() == 0
wait = b.wait_ms()
retry_after = -(-wait // 1000)  # Retry-After takes whole seconds, so round up
print(f"next token in {wait} ms, retry after {retry_after}")
assert wait == 500 and retry_after == 1
second = [b.allow(1000) for _ in range(3)]
print(f"at 1s: sent {len(second)} passed {sum(second)}")
assert sum(second) == 2

# Waiting longer does not save more than the bucket holds.
b = TokenBucket(BURST, RATE)
b.allow(0)
assert sum(b.allow(3_600_000) for _ in range(100)) == BURST

# A client that never stops: ten requests a second for sixty seconds.
b = TokenBucket(BURST, RATE)
times = range(0, 60_001, 100)
passed = [t for t in times if b.allow(t)]
print(f"nonstop: 10 a second for 60s, passed {len(passed)}, refused {len(times) - len(passed)}")
assert len(passed) == BURST + RATE * 60 == 130
for s in (0, 1, 5, 30, 60):
    n = sum(1 for t in passed if t <= s * 1000)
    print(f"passed by {s}s: {n}")
    assert n <= BURST + RATE * s

# The bound holds on random traffic, over every stretch of time.
rng = random.Random(7)
for _ in range(200):
    b = TokenBucket(BURST, RATE)
    t, got = 0, []
    for _ in range(200):
        t += rng.choice([0, 0, 10, 100, 400, 3000])
        if b.allow(t):
            got.append(t)
    for i in range(len(got)):
        for j in range(i, len(got)):
            assert (j - i + 1) * 1000 <= BURST * 1000 + RATE * (got[j] - got[i])
print("random traffic: never more than size plus drip over any stretch")

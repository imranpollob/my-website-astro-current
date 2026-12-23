"""Retries against a service that fails every call: layered retries, and a retry budget."""
import random
from fractions import Fraction as F

import _facts

# layered: each layer tries 4 times, and each try calls the layer below
tries = 1
tree = []
for _ in range(_facts.SRE_LAYERS):
    tries *= _facts.SRE_ATTEMPTS
    tree.append(tries)
assert tries == _facts.SRE_PRODUCT
print("layers " + " ".join(map(str, tree)))


def send(requests, budget):
    """Total calls sent to a dead service. A retry is allowed only while retries / requests is below the budget."""
    sent = retries = seen = 0
    for _ in range(requests):
        seen += 1
        sent += 1
        for _ in range(_facts.SRE_TRIES_PER_REQUEST - 1):
            if budget is not None and F(retries + 1, seen) > budget:
                break
            retries += 1
            sent += 1
    return sent


N = 10_000
plain, capped = send(N, None), send(N, _facts.SRE_RETRY_RATIO)
assert F(plain, N) == 3 and F(capped, N) == F(11, 10)
print(f"dead service: {N} requests, no budget {plain} calls, budget {capped} calls")

# jitter: 100 clients fail at the same instant and all try again
rng = random.Random(7)


def worst_bucket(delays):
    buckets = {}
    for d in delays:
        buckets[int(d * 10)] = buckets.get(int(d * 10), 0) + 1      # 0.1 s buckets
    return max(buckets.values())


fixed = [1.0] * 100
jittered = [rng.uniform(0.5, 1.5) for _ in range(100)]
assert worst_bucket(fixed) == 100 and worst_bucket(jittered) < 25
print(f"jitter: worst 0.1 s fixed {worst_bucket(fixed)} jittered {worst_bucket(jittered)}")
print("delays " + " ".join(f"{d:.2f}" for d in sorted(jittered)[::7]))
hist = [0] * 10
for d in jittered:
    hist[min(9, int((d - 0.5) * 10))] += 1
assert sum(hist) == 100 and max(hist) < 25
print("hist " + " ".join(map(str, hist)))

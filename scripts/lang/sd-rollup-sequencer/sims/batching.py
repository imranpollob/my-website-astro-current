"""Toy batcher: post every N seconds, pay for whole blobs. Packing overhead is ignored."""
import math
import random

from _facts import BLOB_BYTES, SLOT_SECONDS
from _traffic import PER_SECOND, TPS

HOUR = 3600
rng = random.Random(7)


def run(every):
    blobs = 0
    waits = []
    for start in range(0, HOUR, every):
        size = PER_SECOND * every
        blobs += math.ceil(size / BLOB_BYTES)
        waits += [every - rng.uniform(0, every) for _ in range(TPS * every)]
    fill = 100 * PER_SECOND * HOUR / (blobs * BLOB_BYTES)
    return blobs, fill, sum(waits) / len(waits), max(waits)


res = {n: run(n) for n in (SLOT_SECONDS, 60, 120)}
for n, (blobs, fill, mean, worst) in res.items():
    print(f"post every {n} s: blobs per minute {blobs / 60:g} fill {fill:.0f} mean wait {mean:.0f} worst wait {worst:.0f}")

fast, slow = res[SLOT_SECONDS], res[60]
assert fast[0] == 5 * slow[0]            # "five blobs a minute" against one, "five times cheaper"
assert fast[0] / 60 == 5 and slow[0] / 60 == 1
assert fast[1] < 20                      # "under one fifth full"
assert 90 < slow[1] < 95                 # "about nine tenths full"
assert slow[2] > 4 * fast[2]             # the price: data reaches Ethereum later
assert res[120][0] == slow[0]            # waiting past a full blob buys nothing more

"""Toy model of node N1 importing blocks: a call tree with known CPU time per function, and state
reads that go to disk when a small database cache misses. All times are toy parameters, not
measurements of any machine or client."""
import random
from collections import OrderedDict

# CPU time per block, in milliseconds, as (stack, ms), in the order the work runs.
CPU = [
    (("importBlock", "decode"), 5.0),
    (("importBlock", "checkSigs"), 45.0),
    (("importBlock", "runTxs", "execute"), 30.0),
    (("importBlock", "runTxs", "readState"), 10.0),
    (("importBlock", "write"), 10.0),
]
READ_STACK = ("importBlock", "runTxs", "readState", "diskRead")
READS_PER_BLOCK = 2000
KEYS = 50_000
MISS_MS = 0.1                    # toy: one read from disk
CACHE_BEFORE = 40_000           # keys the database cache holds before the upgrade
CACHE_AFTER = 500                # after it: the setting changed
BLOCKS = 300
WARM_BLOCKS = 60                 # read before measuring, so the cache is warm


def cpu_ms():
    return sum(ms for _, ms in CPU)


def misses_per_block(cache_keys, seed=7):
    """Average disk reads per block with an LRU cache of cache_keys keys."""
    rng = random.Random(seed)
    # A skewed read pattern: a few keys are very popular (weight 1 / rank).
    weights = [1 / (i + 1) ** 0.9 for i in range(KEYS)]
    cum, total = [], 0.0
    for w in weights:
        total += w
        cum.append(total)
    cache = OrderedDict()
    counted = 0
    misses = 0
    for block in range(WARM_BLOCKS + BLOCKS):
        for key in rng.choices(range(KEYS), cum_weights=cum, k=READS_PER_BLOCK):
            if key in cache:
                cache.move_to_end(key)
            else:
                if block >= WARM_BLOCKS:
                    misses += 1
                cache[key] = True
                if len(cache) > cache_keys:
                    cache.popitem(last=False)
        if block >= WARM_BLOCKS:
            counted += 1
    return misses / counted


def wait_ms(cache_keys):
    return misses_per_block(cache_keys) * MISS_MS


def sample_cpu(n, seed=7, cpu=None):
    """n samples at random moments of the CPU time; returns a list of stacks."""
    cpu = cpu or CPU
    rng = random.Random(seed)
    stacks = [s for s, _ in cpu]
    weights = [ms for _, ms in cpu]
    return rng.choices(stacks, weights=weights, k=n)


def inclusive(stacks, weight=None):
    """Width of every box of a flame graph: how much of the total had this prefix."""
    out = {}
    weight = weight or [1] * len(stacks)
    total = sum(weight)
    for s, w in zip(stacks, weight):
        for d in range(1, len(s) + 1):
            out[s[:d]] = out.get(s[:d], 0) + w
    return {k: v / total for k, v in out.items()}


def top_edge(stacks, weight=None):
    """The top edge of a flame graph: how much of the total ended in exactly this box."""
    out = {}
    weight = weight or [1] * len(stacks)
    total = sum(weight)
    for s, w in zip(stacks, weight):
        out[s] = out.get(s, 0) + w
    return {k: v / total for k, v in out.items()}


def name(stack):
    return ";".join(stack)

"""A toy node that processes one block per slot, with rare random stalls of several kinds.

Every rate and stall size is made up for the example. Each cause draws from its own seeded stream, so
removing one cause leaves every other block exactly as it was. Times are milliseconds."""
import math
import random

SEED = 7
BLOCKS = 100_000
ARRIVE_MS = 2000                      # the block reaches the node this far into its slot (toy)
SLOT_MS = 12000                       # SLOT_DURATION_MS, consensus-specs mainnet config
BASE = (260, 340)                     # processing time with nothing in the way

# name: (chance per block, smallest extra, largest extra)
CAUSES = {
    "gc_or_lock": (0.003, 400, 600),
    "queue": (0.001, 400, 600),
    "throttle": (0.002, 500, 700),
    "disk": (0.015, 2000, 2500),
    "neighbour": (0.001, 400, 600),
    "lost_packet": (0.001, 1000, 1100),
}


def due_ms(basis_points):
    """get_slot_component_duration_ms from the consensus spec's fork choice."""
    return (basis_points * SLOT_MS + 10000 // 2) // 10000


def blocks(n=BLOCKS, without=()):
    """[(time_ms, set of causes that hit)] for n blocks."""
    base = random.Random(SEED)
    streams = {name: random.Random(f"{SEED}-{name}") for name in CAUSES}
    out = []
    for _ in range(n):
        t, hit = base.uniform(*BASE), set()
        for name, (p, lo, hi) in CAUSES.items():
            r = streams[name]
            happens, extra = r.random() < p, r.uniform(lo, hi)
            if happens and name not in without:
                t += extra
                hit.add(name)
        out.append((t, hit))
    return out


def pct(values, p):
    """Nearest rank percentile: the smallest value that p percent of values do not exceed."""
    s = sorted(values)
    return s[math.ceil(len(s) * p / 100) - 1]

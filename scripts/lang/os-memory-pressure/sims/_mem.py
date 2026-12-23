"""A toy memory model, shared by the sims and figures.py. Sizes are in gigabytes.

It is a teaching model, not the Linux kernel. Real kernels weigh dropping cache against swapping
(vm.swappiness); this toy takes clean cache first, then swaps, then kills.
"""

# ---------- a whole machine: free, cache, swap, then the killer ----------
HOST_GB, SWAP_GB, CACHE_FLOOR_GB = 16.0, 4.0, 0.5
START_PROGRAMS, START_CACHE = 4.0, 11.2          # the same toy machine as part three


def host_state(programs_want):
    """Where programs_want gigabytes of private memory end up: (in_ram, cache, free, swapped, killed)."""
    free = HOST_GB - START_PROGRAMS - START_CACHE
    extra = max(0.0, programs_want - START_PROGRAMS)
    cache = START_CACHE
    from_free = min(extra, free)
    free -= from_free
    extra -= from_free
    from_cache = min(extra, cache - CACHE_FLOOR_GB)
    cache -= from_cache
    extra -= from_cache
    swapped = min(extra, SWAP_GB)
    extra -= swapped
    in_ram = HOST_GB - cache - free if programs_want > START_PROGRAMS else programs_want
    return (round(in_ram, 2), round(cache, 2), round(free, 2), round(swapped, 2), extra > 1e-9)


BLOCK_MS, TOUCHES, DISK_READ_MS = 100.0, 20_000, 0.1      # rough, toy values


def block_ms(programs_want):
    """Time to import a block when some private pages live in swap and touches are spread evenly."""
    swapped = host_state(programs_want)[3]
    return BLOCK_MS + TOUCHES * (swapped / programs_want) * DISK_READ_MS


# ---------- one container: a Go node with a hard limit ----------
LIMIT_GB = 8.0             # the container's memory limit
NODE_HOST_GB = 64.0        # the machine that container runs on
OUTSIDE_GB = 0.4           # memory the Go collector does not manage
BASE_LIVE_GB = 1.0         # live data before any cache has filled
FILL_GB = 0.5              # cache filled per step of the sync
GOGC = 100                 # Go's default: the heap goal is about twice the live data
GC_CPU_AT_GOGC = 0.10      # toy: share of CPU the collector uses with that goal
GC_CPU_CAP = 0.50          # Go limits the collector to roughly half the CPU


def live_at(step, cache_gb):
    return BASE_LIVE_GB + min(cache_gb, FILL_GB * step)


def node_at(step, cache_gb, soft_gb=None):
    """(live, heap, total, gc_share, killed) at one step of the sync."""
    live = live_at(step, cache_gb)
    heap = live * (1 + GOGC / 100)
    if soft_gb is not None:
        heap = min(heap, soft_gb)
    # The collector may not use more than its cap, so the heap grows past a soft limit instead.
    floor = live * (1 + GC_CPU_AT_GOGC / GC_CPU_CAP)
    heap = max(heap, floor)
    share = min(GC_CPU_CAP, GC_CPU_AT_GOGC * live / (heap - live))
    total = heap + OUTSIDE_GB
    return (round(live, 2), round(heap, 2), round(total, 2), round(share, 3), total > LIMIT_GB + 1e-9)


def run_node(cache_gb, soft_gb=None, steps=16):
    """Climb step by step until the sync is done or the container is killed."""
    history = []
    for s in range(steps + 1):
        history.append((s,) + node_at(s, cache_gb, soft_gb))
        if history[-1][-1]:
            break
    return history


# ---------- which process the killer picks ----------
def badness(rss_gb, adj, total_gb):
    """Roughly the kernel's score: memory used, shifted by oom_score_adj (-1000 to 1000)."""
    return rss_gb + adj * total_gb / 1000


def pick(procs, total_gb):
    """procs maps name to (rss_gb, adj). The highest score dies."""
    alive = [n for n in procs if procs[n][1] != -1000]
    return max(alive, key=lambda n: badness(*procs[n], total_gb))

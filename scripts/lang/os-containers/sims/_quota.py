"""A toy of the kernel's CPU bandwidth control, in steps of one millisecond.

One container, a number of threads, a machine with CORES cores. In each PERIOD the threads may use at
most quota_ms of CPU time, summed over all of them. When it is used up they wait for the next period.
The toy ignores the 5 ms slices the real kernel hands to each core, and the burst setting.
All the cores other than the container's are idle: nothing else runs on this toy machine.
"""
CORES = 8
PERIOD = 100
SLOT_MS = 12000
ARRIVE_MS = 3500       # a late block, chosen for the toy


def slot_part_ms(basis_points):
    """get_slot_component_duration_ms from the consensus specs' fork choice."""
    return (basis_points * SLOT_MS + 10000 // 2) // 10000


DUE_MS = slot_part_ms(3333)          # ATTESTATION_DUE_BPS at the time of writing
GLOAS_DUE_MS = slot_part_ms(2500)    # ATTESTATION_DUE_BPS_GLOAS, scheduled in mainnet.yaml
LIMIT = 2              # the validator's CPU limit, chosen for the toy
REQUEST = 1            # its CPU request, chosen for the toy
THREADS = 8
MACHINE_ASKED = (8, 7.5, 3)   # CPU already requested on three toy machines of CORES cores each
WORK_MS = 1600         # CPU time one block needs, over all threads (chosen for the toy)


def run(work_ms, threads, limit_cpus, cores=CORES, period=PERIOD):
    """Returns (finish_ms, segments). segments = [(start, end, running_threads)], 0 = frozen.

    Time starts at the beginning of a period. limit_cpus None means no limit."""
    quota = None if limit_cpus is None else int(limit_cpus * period)
    left, t, used, segs = work_ms, 0, 0, []
    while left > 0:
        if t % period == 0:
            used = 0
        n = min(threads, cores, left)
        if quota is not None:
            n = min(n, quota - used)
        left -= n
        used += n
        if segs and segs[-1][2] == n:
            segs[-1][1] = t + 1
        else:
            segs.append([t, t + 1, n])
        t += 1
    return t, [tuple(s) for s in segs]


def throttled_periods(segs):
    return sum(1 for s in segs if s[2] == 0)


def frozen_ms(segs):
    return sum(e - s for s, e, n in segs if n == 0)

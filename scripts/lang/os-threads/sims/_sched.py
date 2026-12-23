"""Toy scheduler: threads take jobs from one locked queue and run them on a few cores.

Time is in made-up units. A thread takes the queue lock, takes one job (or a batch of them),
then computes each job (a signature check), then optionally waits (a disk or network read, which needs no core). A core that changes to a
different thread pays a fixed switch cost plus a cold-cache refill. Handing the lock on costs
a little extra for every thread asleep in its queue. Only the shape matters, not the values.
"""
from collections import deque

CORES = 4
SLICE = 100        # longest turn before the next thread gets the core
SWITCH = 4         # saving one thread and loading another
COLD = 12          # refilling the caches the last thread left
TAKE = 2           # holding the queue lock to take one job
HANDOFF = 0.25     # extra lock time for each thread waiting for it
JOBS = 2400


def run(threads, work=100, wait=0, jobs=JOBS, cores=CORES, batch=1, record=None):
    """Return a dict of totals. record, if given, collects (tick, core, thread, kind)."""
    phase = ["take"] * threads
    left = [0.0] * threads
    ready = deque(range(threads))
    sleeping = {}                              # thread -> tick it wakes
    waiters = deque()
    owner = None
    queue = jobs                               # jobs not yet taken
    mine = [0] * threads                       # jobs a thread holds but has not run
    done = 0
    on = [None] * cores
    last = [None] * cores
    stall = [0.0] * cores
    turn = [0] * cores
    switches = overhead = lock_sleeps = busy = 0
    tick = 0
    alive = threads
    while alive:
        for t, at in sorted(sleeping.items()):
            if at <= tick:
                del sleeping[t]
                ready.append(t)
        for c in range(cores):
            if on[c] is None:
                if not ready:
                    continue
                # prefer the thread this core ran last, if it is ready
                t = ready.popleft()
                on[c], turn[c] = t, SLICE
                if last[c] is not None and last[c] != t:
                    switches += 1
                    stall[c] = SWITCH + COLD
                last[c] = t
            t = on[c]
            if stall[c] > 0:
                stall[c] -= 1
                overhead += 1
                if record is not None:
                    record.append((tick, c, t, "switch"))
                continue
            if phase[t] == "take" and left[t] <= 0:
                if queue == 0:
                    on[c] = None
                    alive -= 1
                    if owner is None and waiters:  # pass the news on to the next sleeper
                        ready.append(waiters.popleft())
                    continue
                if owner is not None:
                    waiters.append(t)          # sleep until the lock is handed on
                    lock_sleeps += 1
                    on[c] = None
                    continue
                owner = t
                left[t] = TAKE + HANDOFF * len(waiters)
                mine[t] = min(batch, queue)
                queue -= mine[t]
            left[t] -= 1
            turn[c] -= 1
            busy += 1
            if record is not None:
                record.append((tick, c, t, phase[t]))
            if left[t] <= 0:
                if phase[t] == "take":
                    owner = None
                    if waiters:
                        ready.append(waiters.popleft())
                    phase[t], left[t] = "work", work
                else:
                    done += 1
                    mine[t] -= 1
                    if mine[t]:
                        left[t] = work
                    else:
                        phase[t], left[t] = "take", 0
                    if wait:
                        sleeping[t] = tick + 1 + wait
                        on[c] = None
                        continue
            if turn[c] <= 0 and on[c] is not None:
                if ready:
                    ready.append(on[c])
                    on[c] = None
                else:
                    turn[c] = SLICE
        tick += 1
        assert tick < 5_000_000
    assert done == jobs
    return {"time": tick, "rate": jobs / tick, "switches": switches, "overhead": overhead,
            "lock_sleeps": lock_sleeps, "busy": busy}


def speedups(counts, **kw):
    base = run(1, **kw)
    return {n: run(n, **kw)["rate"] / base["rate"] for n in counts}

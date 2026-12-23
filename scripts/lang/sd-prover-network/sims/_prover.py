"""A toy proving service. Every time and count here is made up for the example.

A batch is sealed every INTERVAL seconds. It is cut into PIECES small jobs, each run on one GPU.
The small proofs are combined two at a time until one is left, and that one is wrapped into the
final proof. The chain takes final proofs strictly in batch order.
"""
import heapq
import random

INTERVAL = 60      # a new batch every minute
PIECES = 40        # small jobs per batch
PIECE = 30         # seconds for one small proof on one GPU
COMBINE = 10       # seconds to fold two proofs into one
WRAP = 30          # seconds to wrap the last proof for the chain
DEADLINE = 300     # the proof is due five minutes after its batch is sealed
POOL = 32          # GPU workers
SLOW_CHANCE = 0.01 # one attempt in a hundred runs slowly
SLOW_FACTOR = 10
RETRY_AFTER = 60   # hand an unfinished job to a second worker


def levels(n=PIECES):
    """Proofs left after each round of pairwise folding: 40, 20, 10, 5, 3, 2, 1."""
    out = [n]
    while out[-1] > 1:
        out.append((out[-1] + 1) // 2)
    return out


def work(pieces=PIECES):
    """GPU seconds of normal work for one batch."""
    return pieces * PIECE + (pieces - 1) * COMBINE + WRAP


def run(batches, pool=POOL, slow=0.0, retry=None, seed=7, pieces=lambda b: PIECES,
        forced=(), autoscale=None, horizon=10 ** 7):
    """Event simulation. Oldest batch first. Returns a dict of results.

    forced: set of (batch, level, index) whose first attempt is slow.
    autoscale: dict(step, max, boot, grow_age, shrink_age, every) or None.
    """
    events, n = [], 0

    def push(t, kind, data=None):
        nonlocal n
        heapq.heappush(events, (t, n, kind, data))
        n += 1

    for b in range(batches):
        push(b * INTERVAL, "seal", b)
    if autoscale:
        push(0, "scale", None)

    ready = []                 # (batch, level, index, attempt) waiting for a worker
    running = {}               # attempt id -> (key, start)
    live = {}                  # key -> set of attempt ids still running
    done = set()               # finished keys
    tries = {}                 # key -> attempts started
    counts, final = {}, {}     # batch -> level sizes; batch -> time its wrapped proof is ready
    posted, sealed = {}, {}
    free, size, pending_gpus, next_post, aid = pool, pool, 0, 0, 0
    busy_time, attempts, slow_attempts, slow_batches = 0.0, 0, 0, set()
    peak, sizes, starts, ends = pool, [(0, pool)], {}, {}
    t = 0

    def duration(key, attempt):
        b, lv, i = key
        rng = random.Random(f"{seed}-{b}-{lv}-{i}-{attempt}")
        base = WRAP if lv == len(counts[b]) else (PIECE if lv == 0 else COMBINE)
        is_slow = rng.random() < slow or (attempt == 0 and key in forced)
        return base * (SLOW_FACTOR if is_slow else 1), is_slow

    def start_jobs():
        nonlocal free, aid, attempts, slow_attempts
        while free > 0 and ready:
            b, lv, i, attempt = heapq.heappop(ready)
            key = (b, lv, i)
            if key in done:
                continue
            d, is_slow = duration(key, attempt)
            free -= 1
            aid += 1
            attempts += 1
            if is_slow:
                slow_attempts += 1
                slow_batches.add(b)
            running[aid] = (key, t)
            live.setdefault(key, set()).add(aid)
            starts.setdefault(key, t)
            tries[key] = attempt + 1
            push(t + d, "finish", aid)
            if retry is not None and d > retry:
                push(t + retry, "late", aid)

    def release(a):
        """A worker stops an attempt, finished or cancelled."""
        nonlocal free, busy_time
        key, began = running.pop(a)
        busy_time += t - began
        live[key].discard(a)
        free += 1

    while events:
        t, _, kind, data = heapq.heappop(events)
        if t > horizon:
            break
        if kind == "seal":
            b = data
            sealed[b] = t
            counts[b] = levels(pieces(b))
            for i in range(counts[b][0]):
                heapq.heappush(ready, (b, 0, i, 0))
        elif kind == "finish":
            if data not in running:
                continue                     # cancelled earlier
            key = running[data][0]
            release(data)
            for other in sorted(live[key]):  # first copy wins, stop the rest
                release(other)
            done.add(key)
            ends[key] = t
            b, lv, i = key
            top = len(counts[b]) - 1
            if lv == top + 1:                # the wrap job
                final[b] = t
                while next_post in final:
                    posted[next_post] = t
                    next_post += 1
            elif lv == top:
                heapq.heappush(ready, (b, top + 1, 0, 0))
            else:
                j = i // 2
                kids = [k for k in (2 * j, 2 * j + 1) if k < counts[b][lv]]
                if len(kids) == 1:           # an odd proof moves up for free
                    finish_free(b, lv + 1, j, t, done, ends, ready, counts)
                elif all((b, lv, k) in done for k in kids):
                    heapq.heappush(ready, (b, lv + 1, j, 0))
        elif kind == "late":
            if data in running:
                key = running[data][0]
                heapq.heappush(ready, (*key, tries[key]))
        elif kind == "boot":
            free += data
            size += data
            pending_gpus -= data
            peak = max(peak, size)
            sizes.append((t, size))
        elif kind == "scale":
            waiting = [b for b in sealed if b not in final]
            age = max((t - sealed[b] for b in waiting), default=0)
            a = autoscale
            if age > a["grow_age"] and size + pending_gpus + a["step"] <= a["max"]:
                pending_gpus += a["step"]
                push(t + a["boot"], "boot", a["step"])
            elif age < a["shrink_age"] and size - a["step"] >= pool and free >= a["step"]:
                free -= a["step"]
                size -= a["step"]
                sizes.append((t, size))
            if t < batches * INTERVAL or waiting:
                push(t + a["every"], "scale", None)
        start_jobs()

    return dict(sealed=sealed, final=final, posted=posted, busy=busy_time, attempts=attempts,
                slow_attempts=slow_attempts, slow_batches=slow_batches, peak=peak, sizes=sizes,
                starts=starts, ends=ends, end=t)


def finish_free(b, lv, i, t, done, ends, ready, counts):
    """A proof with no partner is carried to the next round, and may complete a pair there."""
    done.add((b, lv, i))
    ends[(b, lv, i)] = t
    top = len(counts[b]) - 1
    if lv == top:
        heapq.heappush(ready, (b, top + 1, 0, 0))
        return
    j = i // 2
    kids = [k for k in (2 * j, 2 * j + 1) if k < counts[b][lv]]
    if len(kids) == 1:
        finish_free(b, lv + 1, j, t, done, ends, ready, counts)
    elif all((b, lv, k) in done for k in kids):
        heapq.heappush(ready, (b, lv + 1, j, 0))


def delays(r):
    """Seconds from sealing to the chain taking the proof, per posted batch."""
    return [r["posted"][b] - r["sealed"][b] for b in sorted(r["posted"])]


def unproven(r, t):
    """Batches sealed by time t whose proof the chain has not taken yet."""
    return sum(1 for b, s in r["sealed"].items() if s <= t and not (b in r["posted"] and r["posted"][b] <= t))


def late(r):
    return sum(1 for d in delays(r) if d > DEADLINE)


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2]

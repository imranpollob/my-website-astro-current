"""The toy tree on a disk with a fixed speed, one tick at a time. A labelled toy, not a database.

Each tick the disk can write DISK entries. The log and the flushes of the accepted writes are paid
first. What is left goes to one merge at a time. While level 0 holds STOP files or more, no new write
is accepted: that is a stall. A tick is not a second, and these speeds belong to no real disk.
"""
import random

from _compact import Leveled

KEYS = 200_000
DISK = 5_000  # entries the disk can write in one tick
STOP = 12     # files waiting in level 0 before writes are stopped


def loaded(seed=7):
    """A tree that already holds every key, with its levels settled."""
    rng = random.Random(seed)
    tree = Leveled()
    keys = list(range(KEYS))
    rng.shuffle(keys)
    for k in keys:
        tree.put(k, 0)
        if not tree.mem:
            tree.compact()
    return tree, rng


def run(rate, ticks, stop=STOP, seed=7):
    """Offer `rate` new entries per tick. Returns one record per tick."""
    tree, rng = loaded(seed)
    app0, written0 = tree.app, tree.written()
    job, left, debt, history = None, 0, 0, []
    for t in range(ticks):
        budget = DISK - min(debt, DISK)
        debt -= min(debt, DISK)
        taken = 0
        while taken < rate and len(tree.l0) < stop:
            step = min(rate - taken, tree.memtable - len(tree.mem))
            flushed = tree.flushed
            for _ in range(step):
                tree.put(rng.randrange(KEYS), t)
            taken += step
            cost = step + tree.flushed - flushed
            paid = min(cost, budget)
            budget -= paid
            debt += cost - paid
        used_by_merge = 0
        while budget > 0:
            if job is None:
                job = tree.pick()
                if job is None:
                    break
                left = job.cost
            paid = min(left, budget)
            left -= paid
            budget -= paid
            used_by_merge += paid
            if left == 0:
                tree.finish(job)
                job = None
        history.append(dict(tick=t, taken=taken, l0=len(tree.l0), merging=job is not None or used_by_merge > 0,
                            busy=(DISK - budget) / DISK))
    return tree, history, (tree.app - app0), (tree.written() - written0)


def pauses(history):
    """Lengths of the runs of ticks in which no write was taken at all."""
    out, n = [], 0
    for h in history:
        if h["taken"] == 0:
            n += 1
        elif n:
            out.append(n)
            n = 0
    return out + ([n] if n else [])


def files_per_read(tree, samples=2000, seed=11):
    rng = random.Random(seed)
    return sum(tree.get(rng.randrange(KEYS))[1] for _ in range(samples)) / samples

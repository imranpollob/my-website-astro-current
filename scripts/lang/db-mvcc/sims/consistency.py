"""Queries that add up all balances while the indexer writes blocks, in random orders.

Three toy stores run the same blocks: overwrite in place, one lock over the table, and
versions with snapshots. A block is one transaction that moves coins between two of four
accounts in two writes, so the true total never changes. A query reads one row per step.
"""
import random

from _mvcc import setup

START = {"Alice": 50, "Bob": 20, "Carol": 40, "Dave": 30}
TOTAL = sum(START.values())
RUNS = 10_000
BLOCKS = 3


def blocks(rng):
    out = []
    for _ in range(BLOCKS):
        src, dst = rng.sample(list(START), 2)
        out.append((src, dst, rng.randint(1, 10)))
    return out


def in_place(rng, plan):
    bal = dict(START)
    writes = [w for src, dst, n in plan for w in ((src, -n), (dst, n))]
    reads = list(START)
    seen = 0
    while reads:
        if writes and rng.random() < 0.5:
            row, n = writes.pop(0)
            bal[row] += n
        else:
            seen += bal[reads.pop(0)]
    return seen


def locked(rng, plan):
    """The query holds a lock while it reads; a block holds it while it writes."""
    bal = dict(START)
    writes = [w for src, dst, n in plan for w in ((src, -n), (dst, n))]
    reads = list(START)
    owner, seen, waits = None, 0, 0
    while reads:
        if writes and rng.random() < 0.5:
            if owner == "query":
                waits += 1              # the indexer wants to write and cannot
                continue
            row, n = writes.pop(0)
            bal[row] += n
            owner = "indexer" if len(writes) % 2 else None
        else:
            if owner == "indexer":
                waits += 1              # the query waits for the block to finish
                continue
            owner = "query"
            seen += bal[reads.pop(0)]
    return seen, waits


def versions(rng, plan):
    s = setup(START)
    steps = []
    for src, dst, n in plan:
        steps += [("begin", None, 0), ("add", src, -n), ("add", dst, n), ("commit", None, 0)]
    reads = list(START)
    snap, xid, seen, waits = None, None, 0, 0
    while reads:
        if steps and rng.random() < 0.7:
            kind, row, n = steps.pop(0)
            if kind == "begin":
                xid = s.begin()
            elif kind == "commit":
                s.commit(xid)
            else:
                s.update(xid, row, s.latest(row, xid) + n)
        else:
            if snap is None:
                snap = s.snapshot()     # taken at the query's first read
            before = len(reads)
            seen += s.read(reads.pop(0), snap)
            waits += len(reads) == before        # a turn on which the query could not read
    return seen, waits


rng = random.Random(7)
wrong_plain = wrong_locked = wrong_mvcc = lock_wait_runs = version_wait_runs = 0
for _ in range(RUNS):
    plan = blocks(rng)
    seed = rng.random()
    wrong_plain += in_place(random.Random(seed), plan) != TOTAL
    total, waits = locked(random.Random(seed), plan)
    wrong_locked += total != TOTAL
    lock_wait_runs += waits > 0
    total, waits = versions(random.Random(seed), plan)
    wrong_mvcc += total != TOTAL
    version_wait_runs += waits > 0

assert wrong_mvcc == 0 and wrong_locked == 0 and version_wait_runs == 0
assert wrong_plain > 0 and lock_wait_runs > 0
print("runs", RUNS)
print("wrong_total_in_place", wrong_plain)
print("wrong_total_lock", wrong_locked)
print("runs_with_waiting_lock", lock_wait_runs)
print("wrong_total_versions", wrong_mvcc)
print("runs_with_waiting_query_versions", version_wait_runs)

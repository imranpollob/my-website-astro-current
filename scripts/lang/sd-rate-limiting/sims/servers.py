"""Four servers and one client limit: count alone, share one count, or split it. Then the read-then-write race."""
from _limit import FixedWindow

LIMIT, N = 100, 4
SENT = [1000 + i for i in range(400)]  # four hundred requests inside one minute


def run(limiters, pick):
    return sum(limiters[pick(i)].allow(t) for i, t in enumerate(SENT))


def spread(i):
    return i % N


def stuck(i):
    return 0


alone = run([FixedWindow(LIMIT) for _ in range(N)], spread)
one = FixedWindow(LIMIT)
shared = run([one] * N, spread)
split = run([FixedWindow(LIMIT // N) for _ in range(N)], spread)
split_stuck = run([FixedWindow(LIMIT // N) for _ in range(N)], stuck)
print(f"limit {LIMIT}, {N} servers, {len(SENT)} requests")
print(f"each counts alone: passed {alone}")
print(f"one shared count: passed {shared}")
print(f"split {LIMIT // N} each, spread evenly: passed {split}")
print(f"split {LIMIT // N} each, all on one server: passed {split_stuck}")
assert (alone, shared, split, split_stuck) == (400, 100, 100, 25)


# Two servers check one shared count. Each step is one trip to the store.
def read_then_write(start):
    store, passed = start, 0
    seen_a = store
    seen_b = store  # B reads before A writes
    for seen in (seen_a, seen_b):
        if seen < LIMIT:
            passed += 1
            store = seen + 1
    return passed, store


def one_step(start):
    store, passed = start, 0
    for _ in ("A", "B"):
        store += 1  # add and read back in a single step
        if store <= LIMIT:
            passed += 1
    return passed, store


p, s = read_then_write(99)
print(f"read then write from 99: passed {p}, store says {s}, really let in {99 + p}")
assert (p, s, 99 + p) == (2, 100, 101)
p, s = one_step(99)
print(f"one step from 99: passed {p}, really let in {99 + p}")
assert (p, 99 + p) == (1, 100)

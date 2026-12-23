"""The eight-slot story the figures draw: hits, a miss, an eviction, a dirty write-back and a clock sweep.

Every step is computed by the toy pool, so figures.py never places a page by hand.
"""
from _pool import Pool

SLOTS = 8
ALICE_PAGE = 12                       # Alice's and Bob's rows share this page
FILL = [12, 12, 41, 7, 90, 3, 55, 12, 23, 68]     # a warm-up; page 41 ends up the least recently used
NEW_PAGE = 31                         # arrives when the desk is full
AFTER_DIRTY = [7, 90, 3, 55, 23, 68, 31]          # every other page is used again, so page 12 gets old
LAST_PAGE = 19


def run():
    pool, disk = Pool(SLOTS), dict(alice=10, bob=5)
    desk = dict(disk)                 # the copy of page 12 that is in memory
    out = {}

    hit, _, _ = pool.access(ALICE_PAGE)
    assert not hit                    # Alice's read: a miss
    hit, _, _ = pool.access(ALICE_PAGE)
    assert hit                        # Bob's read on the same page: a hit
    for p in FILL[2:]:
        pool.access(p)
    assert len(pool.pages) == SLOTS
    out["full"] = list(pool.pages)    # least recently used first
    out["slot_order"] = slot_order(FILL)

    hit, victim, dirty = pool.access(NEW_PAGE)
    assert (hit, victim, dirty) == (False, 41, False)      # a clean page is just dropped
    out["evicted"] = victim

    hit, _, _ = pool.access(ALICE_PAGE, write=True)         # Alice pays Bob three
    assert hit
    desk["alice"] -= 3
    desk["bob"] += 3
    assert disk == dict(alice=10, bob=5) and desk == dict(alice=7, bob=8)   # the disk copy is old
    out["disk_before"], out["desk_after"] = dict(disk), dict(desk)

    for p in AFTER_DIRTY:
        h, _, _ = pool.access(p)
        assert h
    assert next(iter(pool.pages)) == ALICE_PAGE             # now page 12 is the oldest
    hit, victim, dirty = pool.access(LAST_PAGE)
    assert (hit, victim, dirty) == (False, ALICE_PAGE, True) and pool.written_back == [ALICE_PAGE]
    disk = dict(desk)                                       # write-back happens before the slot is reused
    out["disk_after"] = dict(disk)
    out["written_back"] = victim
    return out


def slot_order(trace):
    """Which page sits in which of the eight slots (slots keep their place; order of use is separate)."""
    slots = []
    for p in trace:
        if p not in slots:
            slots.append(p)
    return slots


CLOCK_COUNTS = [1, 2, 1, 0, 2, 1, 0, 1]


def clock(counts=CLOCK_COUNTS, hand=0):
    """A clock sweep: lower each use count passed, take the first page whose count is zero."""
    counts = list(counts)
    steps = []
    while counts[hand] > 0:
        steps.append((hand, counts[hand], counts[hand] - 1))
        counts[hand] -= 1
        hand = (hand + 1) % len(counts)
    return steps, hand, counts


if __name__ == "__main__":
    s = run()
    print("desk full, oldest first:", s["full"])
    print("page", s["evicted"], "was clean and dropped")
    print("page", s["written_back"], "was dirty: disk", s["disk_before"], "->", s["disk_after"], "before the slot is reused")
    steps, victim, left = clock()
    assert victim == 3 and [c for _, c, _ in steps] == [1, 2, 1]
    print("clock sweep passes", [h for h, _, _ in steps], "takes slot", victim, "counts now", left)

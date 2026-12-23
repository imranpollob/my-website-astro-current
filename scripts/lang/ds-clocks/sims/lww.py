"""Last write wins with a clock that runs behind.

A toy model: S1's clock is right, S2's clock is behind by a chosen skew. Times are milliseconds
past noon on one true timeline that no server can see.
"""
import random

BEHIND_MS = 300                     # S2's error in the story on the cards
SKEWS_MS = (10, 100, 500)
GAP_MS = 1000                       # S2 writes the same key within this long after S1
TRIALS = 1000


class Write:
    def __init__(self, server, true_ms, offset_ms, balance, block, index):
        self.server, self.true_ms, self.balance = server, true_ms, balance
        self.stamp = true_ms + offset_ms
        self.pos = (block, index)


def by_stamp(a, b):
    return b if b.stamp > a.stamp else a


def by_position(a, b):
    return b if b.pos > a.pos else a


# The story: block 100 leaves Alice with 5 coins, block 101 with 8.
FIRST = Write("S1", 500, 0, 5, 100, 2)
SECOND = Write("S2", 600, -BEHIND_MS, 8, 101, 0)


def losses(skew, seed=7):
    """Pairs where the truly later write is thrown away under last write wins."""
    rng = random.Random(seed)
    lost = 0
    for _ in range(TRIALS):
        t = rng.uniform(0, 10_000)
        gap = rng.uniform(0, GAP_MS)
        a = Write("S1", t, 0, 5, 100, 0)
        b = Write("S2", t + gap, -skew, 8, 101, 0)
        if by_stamp(a, b) is a:
            lost += 1
            assert gap <= skew + 1e-6      # only a write closer than the skew can be lost
        # ordering by the block's position never loses the later write
        assert by_position(a, b) is b and by_position(b, a) is b
    return lost


LOST = {s: losses(s) for s in (0,) + SKEWS_MS}

assert SECOND.true_ms > FIRST.true_ms and SECOND.stamp < FIRST.stamp
assert (FIRST.stamp, SECOND.stamp) == (500, 300)
assert by_stamp(FIRST, SECOND) is FIRST and by_stamp(SECOND, FIRST) is FIRST
assert by_position(FIRST, SECOND) is SECOND
assert LOST[0] == 0 and 0 < LOST[10] < LOST[100] < LOST[500]
# the counts the card states
assert (LOST[10], LOST[100], LOST[500]) == (5, 95, 511)

if __name__ == "__main__":
    print(f"story: S1 stamp {FIRST.stamp} (balance {FIRST.balance}), S2 stamp {SECOND.stamp} (balance {SECOND.balance})")
    print(f"last write wins keeps {by_stamp(FIRST, SECOND).balance}; block order keeps {by_position(FIRST, SECOND).balance}")
    for s, n in LOST.items():
        print(f"skew {s} ms: {n} of {TRIALS} later writes lost")

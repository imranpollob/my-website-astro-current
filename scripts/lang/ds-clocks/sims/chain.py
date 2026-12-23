"""Block timestamps: Bitcoin's two bounds, a toy chain, sorting by time, and Ethereum's slots.

Bitcoin: a header's time must be later than the median of the previous 11 blocks and not more
than two hours ahead of the node's clock. median_past() is GetMedianTimePast from BIP-113.
Ethereum: timestamp = genesis_time + slot * 12 s. The miners' clock errors are made up.
"""
import random

SPAN = 11
FUTURE_S = 2 * 60 * 60
SLOT_S = 12


def median_past(times):
    last = sorted(times[-SPAN:])
    return last[len(last) // 2]


def accepts(times, stamp, node_now):
    return median_past(times) < stamp <= node_now + FUTURE_S


def hm(h, m):
    return h * 3600 + m * 60


def clock(s):
    return f"{s // 3600}:{s // 60 % 60:02d}"


# The example on the cards: heights 90 to 100, then 101 and 102.
BEFORE = [hm(*t) for t in ((8, 58), (9, 5), (9, 17), (9, 24), (9, 22), (9, 35), (9, 41), (9, 39), (9, 50), (9, 56), (10, 4))]
BEFORE_HEIGHTS = list(range(90, 101))
B101 = hm(10, 1)
B102 = hm(10, 9)
assert len(BEFORE) == SPAN
assert all(accepts(BEFORE[:i], BEFORE[i], BEFORE[i]) for i in range(1, SPAN))
assert accepts(BEFORE, B101, hm(10, 8)) and B101 < BEFORE[-1]           # earlier than its parent, still valid
assert accepts(BEFORE + [B101], B102, hm(10, 10))
MEDIAN = median_past(BEFORE)
MEDIAN_NEXT = median_past(BEFORE + [B101])
assert MEDIAN_NEXT >= MEDIAN
TOO_OLD = hm(9, 30)
TOO_NEW = hm(12, 30)
assert not accepts(BEFORE, TOO_OLD, hm(10, 8)) and not accepts(BEFORE, TOO_NEW, hm(10, 8))


def toy_chain(n=1000, seed=7, error_s=300):
    """Blocks about ten minutes apart; each miner's clock is off by up to five minutes."""
    rng = random.Random(seed)
    now, times, medians = 0.0, [0], []
    for _ in range(n - 1):
        now += rng.expovariate(1 / 600)
        stamp = round(now + rng.uniform(-error_s, error_s))
        stamp = max(stamp, median_past(times) + 1)          # a miner must beat the median
        assert accepts(times, stamp, now)
        medians.append(median_past(times))
        times.append(stamp)
    assert all(b >= a for a, b in zip(medians, medians[1:]))     # the median never goes back
    return times


TOY = toy_chain()
HEIGHTS = list(range(len(TOY)))
BACKWARDS = sum(b < a for a, b in zip(TOY, TOY[1:]))
assert all(b == a + 1 for a, b in zip(HEIGHTS, HEIGHTS[1:]))
assert BACKWARDS > 0

# Sorting a history by time: Bob pays Alice 1 in block 100, she spends it in block 101.
HISTORY = [(100, 0, BEFORE[-1], +1, "Bob pays Alice"), (101, 0, B101, -1, "Alice pays Bob")]


def running(rows):
    total, out = 0, []
    for r in rows:
        total += r[3]
        out.append(total)
    return out


BY_TIME = sorted(HISTORY, key=lambda r: r[2])
BY_CHAIN = sorted(HISTORY, key=lambda r: (r[0], r[1]))
assert running(BY_TIME) == [-1, 0]
assert running(BY_CHAIN) == [1, 0]


# Ethereum: slot 202 has no block.
def time_at_slot(genesis, slot):
    return genesis + slot * SLOT_S


SLOTS = [200, 201, 203, 204]
MISSED = 202
OFFSETS = [time_at_slot(0, s) - time_at_slot(0, SLOTS[0]) for s in SLOTS]
assert OFFSETS == [0, 12, 36, 48]

if __name__ == "__main__":
    print("example", " ".join(clock(t) for t in BEFORE), "|", clock(B101), clock(B102))
    print(f"median {clock(MEDIAN)} then {clock(MEDIAN_NEXT)}")
    print(f"toy chain: {len(TOY)} blocks, {BACKWARDS} stamped earlier than their parent")
    print(f"sorted by time: {running(BY_TIME)}; by block: {running(BY_CHAIN)}")
    print(f"slot offsets {OFFSETS}")

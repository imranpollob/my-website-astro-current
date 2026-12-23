"""Toy pool of five nodes behind a gateway. All delays and counts are made up.

A new block is made every slot. A healthy node receives it 0.1 to 1.5 seconds later.
Node 5 is stuck: it stopped receiving blocks at block 70 while the others are past 100,
yet it still answers calls. The gateway asks every node for its height once a second.
An answer is "old" when the node that gave it is more than LIMIT blocks behind the
highest height in the pool at that moment.
"""
import bisect
import random

from _facts import SLOT_SECONDS as SLOT

rng = random.Random(7)
FIRST, BLOCKS = 100, 300          # one hour of 12 second slots
STUCK_AT = 70
LIMIT = 1
POLL = 1.0
END = BLOCKS * SLOT

# arrivals[i][k] is when healthy node i receives block FIRST + 1 + k
arrivals = [[SLOT * (k + 1) + rng.uniform(0.1, 1.5) for k in range(BLOCKS)] for _ in range(4)]


def height(node, t):
    if node == 4:
        return STUCK_AT
    return FIRST + bisect.bisect_right(arrivals[node], t)


def head(t):
    return max(height(n, t) for n in range(5))


def eligible(t, limit):
    """What the gateway believes: heights from its last poll."""
    polled = int(t / POLL) * POLL
    hs = [height(n, polled) for n in range(5)]
    return [n for n in range(5) if hs[n] >= max(hs) - limit]


# 1. round robin over all five, against lag aware routing
REQUESTS = 100_000
rr_old = aware_old = aware_one_behind = 0
turn = 0
for i in range(REQUESTS):
    t = rng.uniform(1, END)
    h = head(t)
    rr_old += h - height(i % 5, t) > LIMIT
    pool = eligible(t, LIMIT)
    node = pool[turn % len(pool)]
    turn += 1
    aware_old += h - height(node, t) > LIMIT
    aware_one_behind += h - height(node, t) == 1
assert abs(rr_old / REQUESTS - 0.2) < 0.001   # "one in five answers came from an old block"
assert aware_old == 0                          # "answers more than one block old: none"
assert aware_one_behind > 0                    # which is why the next card pins calls

print(f"limit {LIMIT}")
print(f"stuck node height {STUCK_AT} head at start {FIRST} behind {FIRST - STUCK_AT}")
print(f"requests {REQUESTS}")
print(f"old share round robin {100 * rr_old / REQUESTS:.1f}")
print(f"old share lag aware {100 * aware_old / REQUESTS:.1f}")
print(f"one block behind lag aware {100 * aware_one_behind / REQUESTS:.1f}")

# 2. two calls in a row: "which block is newest?" then "Alice's balance at that block"
PAIRS = 100_000
GAP = 0.05
naive_fail = pinned_fail = 0
for _ in range(PAIRS):
    t = rng.uniform(2, END - 1)
    a, b = rng.choice(eligible(t, LIMIT)), rng.choice(eligible(t + GAP, LIMIT))
    n = height(a, t)
    naive_fail += height(b, t + GAP) < n
    # pinned: the gateway hands out its own polled head, then picks a node it knows has it
    polled = int(t / POLL) * POLL
    n = max(height(x, polled) for x in range(5))
    later = int((t + GAP) / POLL) * POLL
    ready = [x for x in range(5) if height(x, later) >= n]
    assert ready
    pinned_fail += height(rng.choice(ready), t + GAP) < n
assert 1.0 < 100 * naive_fail / PAIRS < 4.0    # "a few in a hundred"
assert pinned_fail == 0

print(f"pairs {PAIRS}")
print(f"second call fails unpinned {100 * naive_fail / PAIRS:.1f}")
print(f"second call fails pinned {100 * pinned_fail / PAIRS:.1f}")

# 3. the price of a stricter limit: how many nodes are left to carry the calls
for limit in (0, 1):
    sizes = [len(eligible(s + 0.5, limit)) for s in range(1, END - 1)]
    print(f"limit {limit} fewest nodes {min(sizes)} most {max(sizes)}")
    assert min(sizes) == (1 if limit == 0 else 4)

# 4. the whole pool stalls: the height check compares nodes only with each other
STALL_AFTER = 1          # every node stops at block 101
stuck_heights = [FIRST + STALL_AFTER] * 5
passing = [n for n in range(5) if stuck_heights[n] >= max(stuck_heights) - LIMIT]
block_age = 60           # seconds since block 101 was made, a made-up moment
MAX_AGE = 3 * SLOT
assert len(passing) == 5             # every node looks healthy
assert block_age > MAX_AGE           # only the block's own time gives it away
print(f"stalled pool passing height check {len(passing)}")
print(f"newest block age {block_age} limit {MAX_AGE}")

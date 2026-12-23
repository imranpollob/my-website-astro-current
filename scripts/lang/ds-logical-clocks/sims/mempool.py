"""Three nodes hear three payments by gossip with random delay (milliseconds, made up)."""
import random

NODES = ["N1", "N2", "N3"]
SENDERS = ["Alice", "Bob", "Carol"]           # three different accounts, so no nonce orders them
HOME = {"Alice": "N1", "Bob": "N2", "Carol": "N3"}     # the node each one sends to
SENT = {"Alice": 0, "Bob": 10, "Carol": 20}
TRIALS = 1000


def arrivals(rng):
    """When each node hears each payment: at once at home, after a random delay elsewhere."""
    return {n: {s: SENT[s] + (0 if HOME[s] == n else rng.randint(30, 200)) for s in SENDERS} for n in NODES}


def order(times):
    return tuple(sorted(SENDERS, key=lambda s: (times[s], s)))


rng = random.Random(7)
differ = 0
for _ in range(TRIALS):
    a = arrivals(rng)
    lists = [order(a[n]) for n in NODES]
    assert all(sorted(x) == SENDERS for x in lists)     # the same payments everywhere
    differ += len(set(lists)) > 1
DIFFER = differ

# The run the cards draw: the first seed where all three nodes list them differently.
seed = 0
while True:
    a = arrivals(random.Random(seed))
    LISTS = {n: order(a[n]) for n in NODES}
    if len(set(LISTS.values())) == 3 and all(len(set(a[n].values())) == 3 for n in NODES):
        break
    seed += 1
TIMES = a
# Concurrent: when each sender sent, their node had heard none of the other payments.
for s in SENDERS:
    assert all(TIMES[HOME[s]][o] > SENT[s] for o in SENDERS if o != s)

# N2 builds the next block, taking its own list here; every node adopts the block's order.
HEIGHT = 101
BLOCK = LISTS["N2"]
STAMPS = {s: (HEIGHT, i) for i, s in enumerate(BLOCK)}
for n in NODES:
    assert sorted(LISTS[n], key=lambda s: STAMPS[s]) == list(BLOCK)

assert 0 < DIFFER <= TRIALS

if __name__ == "__main__":
    print(f"in {DIFFER} of {TRIALS} runs at least two nodes listed the three payments differently")
    print(f"drawn run, seed {seed}:")
    for n in NODES:
        print(f"  {n}: {' '.join(LISTS[n])}   {[TIMES[n][s] for s in LISTS[n]]}")
    for s in BLOCK:
        print(f"  block {STAMPS[s][0]} position {STAMPS[s][1]}: {s}")

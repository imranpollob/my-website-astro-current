"""A toy model of mining with a network delay. Not a real network.

The same model as the earlier short on forks (bc-forks/sims/_net.py), with one addition: miners may have
unequal shares of the mining power. Blocks arrive at random (exponential gaps, mean `interval` seconds).
Each miner builds on the best block it knows: the most work (every block is one unit), and among equals
the one it heard first. A block reaches the other miners `delay` seconds after it is found.
"""
import random


def race(interval, delay, blocks, shares=None, seed=7):
    """Return (stale blocks, per-miner blocks found, per-miner stale blocks)."""
    rng = random.Random(seed)
    miners = len(shares) if shares else 10
    height, parent, who = [0], [-1], [-1]      # block 0 is the shared first block
    tip = [0] * miners
    queue, head, now = [], 0, 0.0

    def hear(m, b):
        if height[b] > height[tip[m]]:          # strictly more work: switch; a tie keeps the first
            tip[m] = b

    for _ in range(blocks):
        now += rng.expovariate(1.0 / interval)
        while head < len(queue) and queue[head][0] <= now:
            _, finder, b = queue[head]
            head += 1
            for m in range(miners):
                if m != finder:
                    hear(m, b)
        finder = rng.choices(range(miners), shares)[0] if shares else rng.randrange(miners)
        b = len(height)
        parent.append(tip[finder])
        height.append(height[tip[finder]] + 1)
        who.append(finder)
        tip[finder] = b
        queue.append((now + delay, finder, b))

    i = max(range(len(height)), key=lambda i: (height[i], -i))
    main = set()
    while i >= 0:
        main.add(i)
        i = parent[i]
    found, stale = [0] * miners, [0] * miners
    for i in range(1, len(height)):
        found[who[i]] += 1
        if i not in main:
            stale[who[i]] += 1
    return len(height) - len(main), found, stale

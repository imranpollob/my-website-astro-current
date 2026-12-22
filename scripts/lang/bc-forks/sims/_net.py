"""A toy model of miners with a network delay. Not a real network.

Blocks arrive at random (exponential gaps, mean `interval` seconds). Each of `miners` equal miners builds on
the best block it knows: the most work (every block is one unit here), and among equals the one it heard first.
A block reaches the other miners `delay` seconds after it is found.
"""
import random


def race(interval, delay, blocks, miners=10, seed=7):
    """Return (stale blocks, list of stale branch lengths) after `blocks` blocks."""
    rng = random.Random(seed)
    height, parent = [0], [-1]                 # block 0 is the shared first block
    tip = [0] * miners                          # each miner's best block
    queue, head, now = [], 0, 0.0              # (arrival time, finder, block), in time order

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
        finder = rng.randrange(miners)
        b = len(height)
        parent.append(tip[finder])
        height.append(height[tip[finder]] + 1)
        tip[finder] = b
        queue.append((now + delay, finder, b))

    best = max(range(len(height)), key=lambda i: (height[i], -i))
    main = set()
    i = best
    while i >= 0:
        main.add(i)
        i = parent[i]
    # A stale branch is a chain of stale blocks hanging off the main chain. Its depth is its longest path:
    # the number of blocks a node on that branch has to undo.
    depth = {}
    for i in range(len(height) - 1, 0, -1):
        if i not in main:
            depth[i] = max(depth.get(i, 0), 1)
            p = parent[i]
            if p not in main:
                depth[p] = max(depth.get(p, 0), depth[i] + 1)
    branches = [d for i, d in depth.items() if parent[i] in main]
    stale = len(height) - len(main)
    return stale, branches

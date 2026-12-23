"""Gossip on a toy network of 12 nodes. Each node tells its neighbours once."""
import itertools

NODES = 12
# a ring with a few shortcuts, so every node has a handful of peers
EDGES = sorted({tuple(sorted(e)) for e in [(i, (i + 1) % NODES) for i in range(NODES)]
                + [(0, 5), (2, 9), (4, 11), (7, 1)]})


def peers(edges, n):
    return sorted({b for a, b in edges if a == n} | {a for a, b in edges if b == n})


def spread(edges, start):
    """Round in which each node first hears the news."""
    heard = {start: 0}
    front = [start]
    for r in itertools.count(1):
        nxt = []
        for n in front:
            for p in peers(edges, n):
                if p not in heard:
                    heard[p] = r
                    nxt.append(p)
        if not nxt:
            return heard
        front = nxt


HEARD = spread(EDGES, 0)
ROUNDS = max(HEARD.values())

if __name__ == "__main__":
    assert len(HEARD) == NODES and ROUNDS == 3
    assert all(len(peers(EDGES, n)) < NODES - 1 for n in range(NODES))   # nobody knows everybody
    print("rounds", ROUNDS)
    print("heard", " ".join(f"{n}:{HEARD[n]}" for n in range(NODES)))
    print("most peers", max(len(peers(EDGES, n)) for n in range(NODES)))

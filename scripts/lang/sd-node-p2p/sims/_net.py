"""A toy peer network: random regular graphs built from a ring lattice by swapping edges."""
import random


def ring(order, first, last):
    """Every node links to the nodes first..last places away around a shuffled ring."""
    n = len(order)
    adj = [set() for _ in range(n)]
    for step in range(first, last + 1):
        for i in range(n):
            a, b = order[i], order[(i + step) % n]
            adj[a].add(b)
            adj[b].add(a)
    assert all(len(s) == 2 * (last - first + 1) for s in adj)
    return adj


def mix(adj, rng, taken):
    """Swap link ends at random. Every node keeps its degree, and no link may copy one in `taken`."""
    edges = [(a, b) for a in range(len(adj)) for b in sorted(adj[a]) if a < b]
    for _ in range(4 * len(edges)):
        i, j = rng.randrange(len(edges)), rng.randrange(len(edges))
        (a, b), (c, d) = edges[i], edges[j]
        if rng.random() < 0.5:
            c, d = d, c
        if len({a, b, c, d}) < 4 or d in adj[a] or b in adj[c] or d in taken[a] or b in taken[c]:
            continue
        adj[a].remove(b), adj[b].remove(a), adj[c].remove(d), adj[d].remove(c)
        adj[a].add(d), adj[d].add(a), adj[c].add(b), adj[b].add(c)
        edges[i], edges[j] = (a, d), (c, b)


def spread(adj, source=0, silent=()):
    """Push on first receipt to every neighbour except the one it came from.

    Returns (hop at which each node first hears, copies received by each node).
    A node in `silent` receives but never passes anything on.
    """
    n = len(adj)
    heard = {source: (0, None)}
    copies = [0] * n
    frontier, hop = [source], 0
    while frontier:
        hop += 1
        nxt = []
        for a in frontier:
            if a in silent:
                continue
            came_from = heard[a][1]
            for b in sorted(adj[a]):
                if b == came_from:
                    continue
                copies[b] += 1
                if b not in heard:
                    heard[b] = (hop, a)
                    nxt.append(b)
        frontier = nxt
    return {k: v[0] for k, v in heard.items()}, copies

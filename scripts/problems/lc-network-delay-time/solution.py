"""Network Delay Time (LeetCode 743): every rung of the short, each a real solution.

times holds one way links [u, v, w]: a signal at node u reaches node v after w time.
Nodes are numbered 1 to n. A signal starts at node k and every node passes it on at once.
Return the time at which the last node first hears it, or -1 if some node never does.
No delay is negative.
"""
from heapq import heappush, heappop


# Rung 1, the obvious way: go down the whole list of links until a round changes nothing
# (the Bellman-Ford method).
def network_delay_rounds(times, n, k):
    best = [float("inf")] * (n + 1)
    best[k] = 0
    changed = True
    while changed:
        changed = False
        for u, v, w in times:
            if best[u] + w < best[v]:
                best[v] = best[u] + w
                changed = True
    answer = max(best[1:])
    return -1 if answer == float("inf") else answer


# Rung 2: always lock the waiting node with the earliest time (Dijkstra's algorithm with a heap).
def network_delay(times, n, k):
    links = [[] for _ in range(n + 1)]
    for u, v, w in times:
        links[u].append((v, w))
    waiting = [(0, k)]
    arrival = {}
    while waiting:
        t, u = heappop(waiting)
        if u in arrival:
            continue
        arrival[u] = t
        for v, w in links[u]:
            if v not in arrival:
                heappush(waiting, (t + w, v))
    if len(arrival) < n:
        return -1
    return max(arrival.values())


# ---------- the example on the cards (used by the tests and figures.py) ----------
N = 5
K = 1
TIMES = [[4, 5, 3], [2, 4, 1], [3, 4, 9], [3, 2, 4], [1, 2, 9], [1, 3, 2]]
# the same network with the last hop turned around: nothing points at node 5 any more
TIMES_FLIPPED = [[5, 4, 3]] + TIMES[1:]


def rounds_trace(times, n, k):
    """For every round of rung 1, one entry per link: (u, v, new time of v, or None when nothing changed)."""
    best = [float("inf")] * (n + 1)
    best[k] = 0
    rounds = []
    changed = True
    while changed:
        changed = False
        steps = []
        for u, v, w in times:
            new = None
            if best[u] + w < best[v]:
                best[v] = new = best[u] + w
                changed = True
            steps.append((u, v, new))
        rounds.append(steps)
    return rounds


def heap_trace(times, n, k):
    """Every pop of rung 2: ('skip', t, u, waiting) or ('lock', t, u, pushes, waiting).
    pushes is a list of (t, v); waiting is what is left in the heap, earliest first."""
    links = [[] for _ in range(n + 1)]
    for u, v, w in times:
        links[u].append((v, w))
    waiting = [(0, k)]
    arrival = {}
    events = []
    while waiting:
        t, u = heappop(waiting)
        if u in arrival:
            events.append(("skip", t, u, sorted(waiting)))
            continue
        arrival[u] = t
        pushes = []
        for v, w in links[u]:
            if v not in arrival:
                heappush(waiting, (t + w, v))
                pushes.append((t + w, v))
        events.append(("lock", t, u, pushes, sorted(waiting)))
    return events

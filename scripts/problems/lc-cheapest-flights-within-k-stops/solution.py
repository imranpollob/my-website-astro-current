"""LeetCode 787, Cheapest Flights Within K Stops.

A trip with at most k stops takes at most k + 1 flights.

cheapest      the answer: one round per allowed flight (Bellman-Ford with a copied row)
try_every_route     the obvious way: follow every trip that fits
cheapest_first_once a tempting shortcut that is WRONG here (each city used once, cheapest first)
in_place            the common bug that is WRONG: one row updated in place
"""
from heapq import heappop, heappush
from math import inf

# the example the cards use: five cities, six one way flights, in this order
N = 5
FLIGHTS = [(0, 1, 10), (1, 2, 10), (2, 3, 10), (3, 4, 10), (1, 3, 30), (0, 3, 50)]
SRC, DST, K = 0, 4, 2


def cheapest(n, flights, src, dst, k):
    cost = [inf] * n
    cost[src] = 0
    for _ in range(k + 1):
        new = cost[:]
        for a, b, price in flights:
            if cost[a] + price < new[b]:
                new[b] = cost[a] + price
        cost = new
    if cost[dst] == inf:
        return -1
    return cost[dst]


def try_every_route(n, flights, src, dst, k):
    leaving = [[] for _ in range(n)]
    for a, b, price in flights:
        leaving[a].append((b, price))
    best = inf

    def fly(city, spent, left):
        nonlocal best
        if city == dst:
            best = min(best, spent)
            return
        if left == 0:
            return
        for nxt, price in leaving[city]:
            fly(nxt, spent + price, left - 1)

    fly(src, 0, k + 1)
    return -1 if best == inf else best


def cheapest_first_once(n, flights, src, dst, k):
    """WRONG on purpose: keeps only the cheapest way into each city."""
    events = trap_trace(n, flights, src, dst, k)
    for kind, price, city, _ in events:
        if kind == "use" and city == dst:
            return price
    return -1


def trap_trace(n, flights, src, dst, k):
    """Every arrival cheapest_first_once takes out: (kind, price, city, flights used)."""
    leaving = [[] for _ in range(n)]
    for a, b, price in flights:
        leaving[a].append((b, price))
    waiting, used, events = [(0, src, 0)], set(), []
    while waiting:
        spent, city, taken = heappop(waiting)
        if city in used:
            events.append(("skip", spent, city, taken))
            continue
        used.add(city)
        events.append(("use", spent, city, taken))
        if city == dst:
            break
        if taken <= k:
            for nxt, price in leaving[city]:
                heappush(waiting, (spent + price, nxt, taken + 1))
    return events


def in_place(n, flights, src, dst, k):
    """WRONG on purpose: reads prices written earlier in the same round."""
    cost = [inf] * n
    cost[src] = 0
    for _ in range(k + 1):
        for a, b, price in flights:
            if cost[a] + price < cost[b]:
                cost[b] = cost[a] + price
    return -1 if cost[dst] == inf else cost[dst]


def round_trace(n, flights, src, k):
    """rows[r] is the price row after r rounds; steps[r - 1] lists the writes of round r
    as (a, b, new price), in flight order."""
    cost = [inf] * n
    cost[src] = 0
    rows, steps = [cost], []
    for _ in range(k + 1):
        new, writes = cost[:], []
        for a, b, price in flights:
            if cost[a] + price < new[b]:
                new[b] = cost[a] + price
                writes.append((a, b, new[b]))
        cost = new
        rows.append(cost)
        steps.append(writes)
    return rows, steps


def route_walk(n, flights, src, dst, k):
    """The flights try_every_route takes, in order: (a, b, total so far, flights used)."""
    leaving = [[] for _ in range(n)]
    for a, b, price in flights:
        leaving[a].append((b, price))
    taken = []

    def fly(city, spent, used):
        if city == dst or used == k + 1:
            return
        for nxt, price in leaving[city]:
            taken.append((city, nxt, spent + price, used + 1))
            fly(nxt, spent + price, used + 1)

    fly(src, 0, 0)
    return taken

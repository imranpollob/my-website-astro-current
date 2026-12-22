"""Min Cost to Connect All Points (LeetCode 1584): every rung of the short, each a real solution.

points is a list of distinct [x, y] pairs. Linking two points costs their Manhattan distance, the
steps across plus the steps up or down. Return the smallest total cost that connects every point.

Facts used: a network with no loop on n points has n - 1 links, and the cheapest link leaving a
group of points is safe to take (Wikipedia, Minimum spanning tree: cut property). There are
n ** (n - 2) such networks on n labelled points (Wikipedia, Cayley's formula). Keeping one cheapest
link per outside point is the O(n^2) Prim's algorithm for dense graphs (cp-algorithms, Prim).
"""
import math
from itertools import combinations

# the short's own example, with the letters the cards use
NAMES = "PQRSTU"
POINTS = [[0, 5], [2, 2], [3, 4], [8, 4], [9, 2], [11, 1]]
OFFICIAL = [([[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]], 20), ([[3, 12], [-2, 5], [-4, 1]], 18)]


def dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# Rung 1, the obvious way: try every set of n - 1 links and keep the cheapest one that connects all.
def connects_all(n, links):
    reached, grew = {0}, True
    while grew:
        grew = False
        for i, j in links:
            if (i in reached) != (j in reached):
                reached |= {i, j}
                grew = True
    return len(reached) == n


def try_every_set(points):
    n = len(points)
    best = math.inf
    for links in combinations(combinations(range(n), 2), n - 1):
        if connects_all(n, links):
            best = min(best, sum(dist(points[i], points[j]) for i, j in links))
    return best


# Rung 2: grow one network, and measure every inside-to-outside link again in every round.
def measure_again(points):
    inside, outside = [0], set(range(1, len(points)))
    total = 0
    while outside:
        cost, q = min((dist(points[p], points[q]), q) for p in inside for q in outside)
        total += cost
        inside.append(q)
        outside.remove(q)
    return total


# Rung 3, the answer: keep one number per outside point, its cheapest link to the network.
def min_cost_connect_points(points):
    n = len(points)
    best = {i: math.inf for i in range(n)}
    best[0] = 0
    total = 0
    while best:
        p = min(best, key=best.get)
        total += best.pop(p)
        px, py = points[p]
        for q in best:
            x, y = points[q]
            d = abs(px - x) + abs(py - y)
            best[q] = min(best[q], d)
    return total


# Another view (Kruskal): sort every link, and take each one unless it would close a loop.
def sorted_links(points):
    n = len(points)
    links = sorted((dist(points[i], points[j]), i, j) for i, j in combinations(range(n), 2))
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    for d, i, j in links:
        a, b = find(i), find(j)
        if a != b:
            parent[b] = a
            total += d
    return total


# The mistake on the "Watch out" card: overwrite each number instead of keeping the smaller one.
def overwrite_the_number(points):
    n = len(points)
    best = {i: math.inf for i in range(n)}
    best[0] = 0
    total = 0
    while best:
        p = min(best, key=best.get)
        total += best.pop(p)
        for q in best:
            best[q] = dist(points[p], points[q])
    return total


# ---------- traces for the figures (tested) ----------
def mistake_links(points):
    """The links overwrite_the_number ends up buying, in order."""
    n = len(points)
    best = {i: math.inf for i in range(n)}
    best[0] = 0
    via, links = {}, []
    while best:
        p = min(best, key=best.get)
        best.pop(p)
        if p in via:
            links.append((via[p], p))
        for q in best:
            best[q], via[q] = dist(points[p], points[q]), p
    return links


def nearest_links(points):
    """Every point takes its nearest other point (ties: the lower index). The links, without repeats."""
    n = len(points)
    links = []
    for i in range(n):
        j = min((k for k in range(n) if k != i), key=lambda k: (dist(points[i], points[k]), k))
        link = tuple(sorted((i, j)))
        if link not in links:
            links.append(link)
    return links


def groups(n, links):
    label = list(range(n))
    for i, j in links:
        old, new = label[j], label[i]
        label = [new if g == old else g for g in label]
    return sorted(sorted(i for i in range(n) if label[i] == g) for g in set(label))


def rescan_trace(points):
    """Rung 2, round by round: (links measured, (cost, inside point, new point))."""
    inside, outside = [0], set(range(1, len(points)))
    rounds = []
    while outside:
        links = [(p, q) for p in inside for q in sorted(outside)]
        cost, q, p = min((dist(points[p], points[q]), q, p) for p, q in links)
        rounds.append((links, (cost, p, q)))
        inside.append(q)
        outside.remove(q)
    return rounds


def table_trace(points):
    """Rung 3, pick by pick: (point, its cost, the link's other end, table after offering its links)."""
    n = len(points)
    best = {i: math.inf for i in range(n)}
    best[0] = 0
    via = {0: None}
    steps = []
    while best:
        p = min(best, key=best.get)
        cost = best.pop(p)
        for q in best:
            d = dist(points[p], points[q])
            if d < best[q]:
                best[q], via[q] = d, p
        steps.append((p, cost, via[p], {q: (best[q], via[q]) for q in best}))
    return steps


def sorted_trace(points):
    """Kruskal's links in order, until n - 1 are taken: (cost, i, j, taken)."""
    n = len(points)
    taken, out = [], []
    for d, i, j in sorted((dist(points[i], points[j]), i, j) for i, j in combinations(range(n), 2)):
        if len(taken) == n - 1:
            break
        together = any(i in g and j in g for g in groups(n, taken))
        if not together:
            taken.append((i, j))
        out.append((d, i, j, not together))
    return out


# ---------- counts for the cost cards (tested against the loops above) ----------
def number_of_sets(n):
    return math.comb(n * (n - 1) // 2, n - 1)


def number_of_networks(n):
    return n ** (n - 2) if n > 1 else 1


def measured_again(n):
    """Distances measured by measure_again: k points inside times n - k outside, each round."""
    return sum(k * (n - k) for k in range(1, n))


def measured_once(n):
    """Distances measured by min_cost_connect_points: every pair exactly once."""
    return n * (n - 1) // 2

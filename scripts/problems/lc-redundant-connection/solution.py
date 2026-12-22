"""Redundant Connection (LeetCode 684): every rung of the short, each a real solution.

A network of n computers, labelled 1 to n, was a tree, and then one extra cable was added, so there
are n cables. edges lists them as [a, b]. Return a cable that can be removed to leave a tree. If
several can, return the one listed last.

Facts used (Wikipedia, Tree (graph theory)): a connected graph with n vertices and n - 1 edges is a tree.
"""


# Rung 1, the obvious way: take out one cable at a time, last first, and see if every computer is still reachable.
def _all_reachable(n, cables):
    adj = [[] for _ in range(n + 1)]
    for a, b in cables:
        adj[a].append(b)
        adj[b].append(a)
    seen, stack = {1}, [1]
    while stack:
        c = stack.pop()
        for d in adj[c]:
            if d not in seen:
                seen.add(d)
                stack.append(d)
    return len(seen) == n


def remove_and_check(edges):
    n = len(edges)
    for i in range(n - 1, -1, -1):
        if _all_reachable(n, edges[:i] + edges[i + 1:]):
            return edges[i]


# Rung 2: before adding each cable, search for a route between its two ends.
def _route(adj, a, b):
    """Search from a. Returns the computers met, in order, and came_from (who reached each one)."""
    came_from, order, stack = {a: None}, [a], [a]
    while stack:
        c = stack.pop()
        if c == b:
            break
        for d in adj[c]:
            if d not in came_from:
                came_from[d] = c
                order.append(d)
                stack.append(d)
    return order, came_from


def search_first(edges):
    adj = [[] for _ in range(len(edges) + 1)]
    for a, b in edges:
        if b in _route(adj, a, b)[1]:
            return [a, b]
        adj[a].append(b)
        adj[b].append(a)


# Rung 3, the key idea: each computer points to a parent, and the root names its group.
def redundant_connection(edges):
    parent = list(range(len(edges) + 1))
    size = [1] * (len(edges) + 1)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return [a, b]
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]


# Another view: cut off the dead ends again and again. What is left is the loop.
def trim_dead_ends(edges):
    adj = [set() for _ in range(len(edges) + 1)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    ends = [c for c in range(1, len(edges) + 1) if len(adj[c]) == 1]
    while ends:
        c = ends.pop()
        d = adj[c].pop()
        adj[d].remove(c)
        if len(adj[d]) == 1:
            ends.append(d)
    for a, b in reversed(edges):
        if adj[a] and adj[b]:
            return [a, b]


# A common mistake, shown on the "Watch out" card: joining the two computers, not their roots.
def join_the_computers_wrong(edges):
    parent = list(range(len(edges) + 1))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for a, b in edges:
        if find(a) == find(b):
            return [a, b]
        parent[b] = a


# ---------- the examples on the cards (used by the tests and figures.py) ----------
N = 7
CABLES = [[1, 2], [4, 5], [2, 3], [3, 4], [2, 5], [1, 6], [5, 7]]      # answer [2, 5]
LOOP_CABLES = [[4, 5], [2, 3], [3, 4], [2, 5]]                          # the four cables on the loop, in list order
WRONG = [[1, 3], [2, 3], [1, 2]]                                        # the mistake returns None here
OFFICIAL = [([[1, 2], [1, 3], [2, 3]], [2, 3]),
            ([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]], [1, 4])]


def removal_trace(edges):
    """Rung 1's tries in order: (index of the cable taken out, computers cut off from computer 1)."""
    n = len(edges)
    out = []
    for i in range(n - 1, -1, -1):
        rest = edges[:i] + edges[i + 1:]
        adj = [[] for _ in range(n + 1)]
        for a, b in rest:
            adj[a].append(b)
            adj[b].append(a)
        seen, stack = {1}, [1]
        while stack:
            c = stack.pop()
            for d in adj[c]:
                if d not in seen:
                    seen.add(d)
                    stack.append(d)
        lost = [c for c in range(1, n + 1) if c not in seen]
        out.append((i, lost))
        if not lost:
            break
    return out


def search_trace(edges):
    """For each cable in order: (a, b, computers the search from a met, the route a..b or None)."""
    adj = [[] for _ in range(len(edges) + 1)]
    out = []
    for a, b in edges:
        order, came_from = _route(adj, a, b)
        route = None
        if b in came_from:
            route = [b]
            while came_from[route[-1]] is not None:
                route.append(came_from[route[-1]])
            route.reverse()
        out.append((a, b, order, route))
        if route:
            break
        adj[a].append(b)
        adj[b].append(a)
    return out


def union_trace(edges):
    """Events of rung 3, mirroring redundant_connection. One entry per cable read:
    dict(a, b, climb_a, climb_b (computers find stood on, first to root), ra, rb, same,
         halved [(x, old, new)] (parent pointers find changed), parent (after, index 0 unused))."""
    parent = list(range(len(edges) + 1))
    size = [1] * (len(edges) + 1)
    out = []

    def find(x, halved):
        climb = [x]
        while parent[x] != x:
            old = parent[x]
            parent[x] = parent[parent[x]]
            if parent[x] != old:
                halved.append((x, old, parent[x]))
                climb.append(old)
            x = parent[x]
            climb.append(x)
        return x, climb

    for a, b in edges:
        halved = []
        ra, ca = find(a, halved)
        rb, cb = find(b, halved)
        same = ra == rb
        if not same:
            big, small = (rb, ra) if size[ra] < size[rb] else (ra, rb)
            parent[small] = big
            size[big] += size[small]
        out.append(dict(a=a, b=b, climb_a=ca, climb_b=cb, ra=ra, rb=rb, same=same, halved=halved,
                        parent=list(parent)))
        if same:
            break
    return out


def trim_rounds(edges):
    """The dead ends cut in each round, then the computers left (the loop)."""
    adj = {c: set() for c in range(1, len(edges) + 1)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    rounds = []
    while True:
        ends = [c for c in adj if len(adj[c]) == 1]
        if not ends:
            return rounds, sorted(adj)
        rounds.append(ends)
        for c in ends:
            for d in adj.pop(c):
                adj[d].discard(c)


# ---------- the counts on the cost cards ----------
def removal_steps(edges):
    """Cables read to list the neighbours, plus computers visited, over all of rung 1's tries."""
    n = len(edges)
    return sum((n - 1) + (n - len(lost)) for _, lost in removal_trace(edges))


def search_steps(edges):
    """Computers visited by all of rung 2's searches."""
    return sum(len(order) for _, _, order, _ in search_trace(edges))


def find_steps(edges):
    """(find calls, parent pointers followed) by rung 3."""
    parent = list(range(len(edges) + 1))
    size = [1] * (len(edges) + 1)
    calls = follows = 0
    for a, b in edges:
        roots = []
        for x in (a, b):
            calls += 1
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
                follows += 1
            roots.append(x)
        ra, rb = roots
        if ra == rb:
            break
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]
    return calls, follows


def worst_for_removal(n):
    """A triangle first, then a long tail: rung 1 tries every tail cable before it reaches the loop."""
    return [[1, 2], [2, 3], [1, 3]] + [[i, i + 1] for i in range(3, n)]


def worst_for_search(n):
    """One long line, then the cable that closes it: every search walks the whole line so far."""
    return [[i, i + 1] for i in range(1, n)] + [[1, n]]

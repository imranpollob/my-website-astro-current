"""Graph Valid Tree (LeetCode 261): every rung of the short, each a real solution.

n towns are numbered 0 to n - 1, and edges is a list of roads [a, b], each joining two
different towns both ways. Return True when the roads make a valid tree: you can travel
between any two towns, and there is no loop.

Facts used (Wikipedia, Tree (graph theory)): a tree on n vertices has exactly n - 1 edges, and a graph
with n - 1 edges and no cycle is a tree, as is a connected graph with n - 1 edges.
"""
from collections import deque


def _route(adj, a, b):
    """Search the map so far from a. Returns the towns met, in order, and whether b was among them."""
    seen, order, stack = {a}, [a], [a]
    while stack:
        t = stack.pop()
        if t == b:
            return order, True
        for u in adj[t]:
            if u not in seen:
                seen.add(u)
                order.append(u)
                stack.append(u)
    return order, False


# Rung 1, the obvious way: before adding each road, search for a route between its two ends.
def valid_tree_search(n, edges):
    if len(edges) != n - 1:
        return False
    adj = [[] for _ in range(n)]
    for a, b in edges:
        if _route(adj, a, b)[1]:
            return False
        adj[a].append(b)
        adj[b].append(a)
    return True


# Rung 2, the key idea: each town points to a parent, and the root names its group.
def valid_tree(n, edges):
    if len(edges) != n - 1:
        return False
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        parent[rb] = ra
    return True


# Another rung (tested, not shown): with n - 1 roads, one walk from town 0 that reaches every town proves it.
def valid_tree_walk(n, edges):
    if len(edges) != n - 1:
        return False
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen, queue = {0}, deque([0])
    while queue:
        t = queue.popleft()
        for u in adj[t]:
            if u not in seen:
                seen.add(u)
                queue.append(u)
    return len(seen) == n


# The oracle for the tests: straight from the definition, with no counting shortcut.
# A tree is connected, and it falls apart if any single road is removed (Wikipedia, Tree (graph theory)).
def _connected(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen, stack = {0}, [0]
    while stack:
        t = stack.pop()
        for u in adj[t]:
            if u not in seen:
                seen.add(u)
                stack.append(u)
    return len(seen) == n


def valid_tree_definition(n, edges):
    if not _connected(n, edges):
        return False
    return all(not _connected(n, edges[:i] + edges[i + 1:]) for i in range(len(edges)))


# ---------- the examples on the cards (used by the tests and figures.py) ----------
N = 6
TREE = [[0, 1], [2, 3], [1, 3], [3, 4], [4, 5]]            # true
LOOP = [[0, 1], [1, 2], [2, 0], [3, 4], [4, 5]]            # five roads, but a loop and a lost town group: false
TOO_MANY = TREE + [[0, 5]]                                 # six roads: false at once
TOO_FEW = [[0, 1], [1, 3], [3, 2], [4, 5]]                 # four roads: false at once
NO_LOOP_SPLIT = (4, [[0, 1], [2, 3]])                      # n = 4, no loop, but two groups: false
OFFICIAL = [(5, [[0, 1], [0, 2], [0, 3], [1, 4]], True), (5, [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]], False)]


def search_trace(n, edges):
    """For each road in order: (a, b, towns the search from a met, in order, whether b was found)."""
    adj = [[] for _ in range(n)]
    out = []
    for a, b in edges:
        order, found = _route(adj, a, b)
        out.append((a, b, order, found))
        if found:
            break
        adj[a].append(b)
        adj[b].append(a)
    return out


def search_steps(n, edges):
    """Total towns met by all the searches (the repeated work of rung 1)."""
    return sum(len(o) for _, _, o, _ in search_trace(n, edges))


def union_trace(n, edges):
    """Events of rung 2, mirroring valid_tree. One entry per road read:
    dict(a, b, climb_a, climb_b (towns find stood on, first to root), ra, rb, same,
         halved [(x, old, new)] (parent pointers find changed), parent (after), groups (after))."""
    parent = list(range(n))
    groups = n
    out = []

    def find(x, halved):
        climb = [x]
        while parent[x] != x:
            old = parent[x]
            parent[x] = parent[parent[x]]
            if parent[x] != old:
                halved.append((x, old, parent[x]))
            x = parent[x]
            climb.append(x)
        return x, climb

    for a, b in edges:
        halved = []
        ra, ca = find(a, halved)
        rb, cb = find(b, halved)
        same = ra == rb
        if not same:
            parent[rb] = ra
            groups -= 1
        out.append(dict(a=a, b=b, climb_a=ca, climb_b=cb, ra=ra, rb=rb, same=same, halved=halved,
                        parent=list(parent), groups=groups))
        if same:
            break
    return out


def find_steps(n, edges):
    """Total parent pointers followed by all the finds of rung 2."""
    parent = list(range(n))
    steps = 0
    for a, b in edges:
        roots = []
        for x in (a, b):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
                steps += 1
            roots.append(x)
        if roots[0] == roots[1]:
            return steps
        parent[roots[1]] = roots[0]
    return steps

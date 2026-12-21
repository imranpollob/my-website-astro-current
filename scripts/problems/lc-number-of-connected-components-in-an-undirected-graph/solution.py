"""Number of Connected Components in an Undirected Graph (LeetCode 323): every rung of the short.

n towns are numbered 0 to n - 1, and each road [a, b] joins two towns (it goes both ways).
Return how many groups there are, where a group is every town that can reach each other by roads.
A town with no road is a group of its own.
"""
from collections import deque


def _adjacent(n, edges):
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def _reach(adj, start, seen=None):
    """The towns reachable from `start`, in the order a search meets them (nearest first).
    With a shared `seen` list, towns already marked are not met again."""
    seen = seen if seen is not None else [False] * len(adj)
    seen[start] = True
    order, queue = [start], deque([start])
    while queue:
        t = queue.popleft()
        for nxt in adj[t]:
            if not seen[nxt]:
                seen[nxt] = True
                order.append(nxt)
                queue.append(nxt)
    return order


def count_components_search_all(n, edges):
    """Rung 1, the obvious way: search from every town, and count the different groups it finds."""
    adj = _adjacent(n, edges)
    groups = {frozenset(_reach(adj, start)) for start in range(n)}
    return len(groups)


def count_components_marks(n, edges):
    """Rung 2: mark towns as they are met, and search only from a town that is not marked."""
    adj = _adjacent(n, edges)
    seen = [False] * n
    groups = 0
    for start in range(n):
        if not seen[start]:
            _reach(adj, start, seen)
            groups += 1
    return groups


# Rung 3: union-find. Start with n groups; every road that joins two different groups removes one.
def find(parent, x):
    root = x
    while parent[root] != root:
        root = parent[root]
    while x != root:
        nxt = parent[x]
        parent[x] = root
        x = nxt
    return root


def count_components(n, edges):
    parent = list(range(n))
    size = [1] * n
    groups = n
    for a, b in edges:
        ra = find(parent, a)
        rb = find(parent, b)
        if ra != rb:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            groups -= 1
    return groups


def count_components_wrong(n, edges):
    """The bug on the 'watch out' card: count the different values in the parent list.
    A parent is not always a root, so this can count too many."""
    parent = list(range(n))
    size = [1] * n
    for a, b in edges:
        ra = find(parent, a)
        rb = find(parent, b)
        if ra != rb:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
    return len(set(parent))


# ---------- the example on the cards (used by the tests and figures.py) ----------
N = 9
EDGES = [[3, 4], [5, 6], [0, 1], [3, 1], [4, 0], [7, 6], [2, 4]]     # town 8 has no road


def search_trace(n, edges):
    """For each start town: the towns its search meets, in order (rung 1)."""
    adj = _adjacent(n, edges)
    return [_reach(adj, s) for s in range(n)]


def marks_trace(n, edges):
    """Rung 2: a list of (start town, towns it marks, in order) for the towns a search starts from,
    and the towns skipped because they were already marked."""
    adj = _adjacent(n, edges)
    seen = [False] * n
    starts, skipped = [], []
    for s in range(n):
        if seen[s]:
            skipped.append(s)
        else:
            starts.append((s, _reach(adj, s, seen)))
    return starts, skipped


def union_trace(n, edges):
    """Run the rung-3 code road by road. One event per road: the roots found, whether it merged,
    the parent list and the sizes after it, and the group count after it."""
    parent = list(range(n))
    size = [1] * n
    groups, events = n, []
    for a, b in edges:
        before = parent[:]
        pa, pb = _path(before, a), _path(before, b)
        ra = find(parent, a)
        rb = find(parent, b)
        merged = ra != rb
        if merged:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            groups -= 1
        events.append(dict(edge=(a, b), path_a=pa, path_b=pb, merged=merged, before=before,
                           after=parent[:], size=size[:], groups=groups))
    return events


def _path(parent, x):
    path = [x]
    while parent[path[-1]] != path[-1]:
        path.append(parent[path[-1]])
    return path


def visit_counts(n, edges):
    """For the cost card: towns visited by each search of rung 1, and their total."""
    per = [len(o) for o in search_trace(n, edges)]
    return per, sum(per)

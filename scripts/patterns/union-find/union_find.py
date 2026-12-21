"""Union-find (disjoint set union) for the Coding Patterns short, part 23.

parent[x] is x's parent; a root is its own parent and names its group.
find follows parents to the root and then points every computer it passed
straight at the root (path compression). union hangs the smaller tree under
the bigger root (union by size); on a tie, the root of a stays the root.
"""


def find(parent, x):
    root = x
    while parent[root] != root:
        root = parent[root]
    while x != root:
        nxt = parent[x]
        parent[x] = root
        x = nxt
    return root


def union(parent, size, a, b):
    ra = find(parent, a)
    rb = find(parent, b)
    if ra == rb:
        return False
    if size[ra] < size[rb]:
        ra, rb = rb, ra
    parent[rb] = ra
    size[ra] += size[rb]
    return True


def count_networks(n, cables):
    parent = list(range(n))
    size = [1] * n
    groups, counts = n, []
    for a, b in cables:
        if union(parent, size, a, b):
            groups -= 1
        counts.append(groups)
    return counts


def extra_cable(n, cables):
    parent = list(range(n))
    size = [1] * n
    for a, b in cables:
        if not union(parent, size, a, b):
            return a, b
    return None


# ---------- the careless version (for the tall-chain card) ----------
def find_plain(parent, x):
    while parent[x] != x:
        x = parent[x]
    return x


def union_careless(parent, a, b):
    """Always hang a's tree under b's root, with no size check and no compression."""
    ra, rb = find_plain(parent, a), find_plain(parent, b)
    if ra == rb:
        return False
    parent[ra] = rb
    return True


# ---------- the examples on the cards ----------
N = 8
CABLES = [(0, 1), (2, 3), (4, 5), (6, 7), (1, 3), (2, 1), (5, 7)]
EXTRA_N = 5
EXTRA_CABLES = [(0, 1), (1, 2), (0, 3), (3, 4), (2, 3)]
CHAIN_N = 5
CHAIN_UNIONS = [(0, 1), (1, 2), (2, 3), (3, 4)]


def path_to_root(parent, x):
    path = [x]
    while parent[path[-1]] != path[-1]:
        path.append(parent[path[-1]])
    return path


def union_trace(n, cables):
    """Run the real union on each cable and record what the cards draw."""
    parent, size = list(range(n)), [1] * n
    groups, events = n, []
    for a, b in cables:
        before = parent[:]
        pa, pb = path_to_root(before, a), path_to_root(before, b)
        joined = union(parent, size, a, b)
        groups -= joined
        events.append(dict(cable=(a, b), path_a=pa, path_b=pb, joined=joined,
                           before=before, after=parent[:], size=size[:], groups=groups))
    return events


def compress_trace(parent, x):
    """The redirects find makes, in order: (computer, old parent, root)."""
    before = parent[:]
    root = find(parent, x)
    path = path_to_root(before, x)
    moves = [(v, before[v], root) for v in path[:-1] if before[v] != root]
    return path, moves


def careless_chain():
    parent = list(range(CHAIN_N))
    for a, b in CHAIN_UNIONS:
        union_careless(parent, a, b)
    return parent


def by_size_star():
    parent, size = list(range(CHAIN_N)), [1] * CHAIN_N
    for a, b in CHAIN_UNIONS:
        union(parent, size, a, b)
    return parent

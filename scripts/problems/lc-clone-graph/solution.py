"""Clone Graph (LeetCode 133): every rung of the short, each a real solution (or, for rung 0, the
attempt that never ends).

A node has a value and a list of neighbours. The links work both ways. Given one node of a connected
graph, return a deep copy: new nodes, with the same values and the same neighbour lists, and nothing
shared with the original.

Facts used: Wikipedia, Object copying (a deep copy duplicates the objects it refers to, too); Wikipedia,
Depth-first search (marking visited vertices stops a walk from going round a cycle forever).
"""
from collections import deque


class Node:
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []


class Runaway(Exception):
    """Rung 0 made more copies than its budget allows: it would never stop."""


# Rung 0, the attempt that never ends: copy every node you arrive at, then copy its neighbours.
def clone_forgetful(node, budget=1000):
    if node is None:
        return None
    made = [0]

    def copy(old):
        made[0] += 1
        if made[0] > budget:
            raise Runaway(budget)
        new = Node(old.val)
        for nb in old.neighbors:
            new.neighbors.append(copy(nb))
        return new

    return copy(node)


# Rung 1, the obvious way: keep a list of (original, copy) pairs, and scan it before making a copy.
def clone_list(node):
    if node is None:
        return None
    pairs = []

    def copy(old):
        for o, n in pairs:
            if o is old:
                return n
        new = Node(old.val)
        pairs.append((old, new))
        for nb in old.neighbors:
            new.neighbors.append(copy(nb))
        return new

    return copy(node)


# Rung 2, the key idea: a dictionary from each original node to its copy, filled before the neighbours.
def clone_graph(node):
    if node is None:
        return None
    copies = {}

    def copy(old):
        if old in copies:
            return copies[old]
        new = Node(old.val)
        copies[old] = new
        for nb in old.neighbors:
            new.neighbors.append(copy(nb))
        return new

    return copy(node)


# Another rung (tested, not shown): the same dictionary, with a queue instead of the call stack.
def clone_queue(node):
    if node is None:
        return None
    copies = {node: Node(node.val)}
    queue = deque([node])
    while queue:
        old = queue.popleft()
        for nb in old.neighbors:
            if nb not in copies:
                copies[nb] = Node(nb.val)
                queue.append(nb)
            copies[old].neighbors.append(copies[nb])
    return copies[node]


# ---------- helpers for the tests and the figures ----------
def build(adj):
    """The nodes for an adjacency list (value i + 1 for list position i). Returns the first node, or None."""
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbs]
    return nodes[0]


def to_adj(node):
    """The adjacency list of the graph reachable from node (by value, in order)."""
    if node is None:
        return []
    seen, order, stack = {id(node)}, [node], [node]
    while stack:
        t = stack.pop()
        for u in t.neighbors:
            if id(u) not in seen:
                seen.add(id(u))
                order.append(u)
                stack.append(u)
    order.sort(key=lambda x: x.val)
    return [[u.val for u in t.neighbors] for t in order]


def reachable(node):
    """Every node object reachable from node, found by identity."""
    seen, order, stack = {id(node)}, [node], [node]
    while stack:
        t = stack.pop()
        for u in t.neighbors:
            if id(u) not in seen:
                seen.add(id(u))
                order.append(u)
                stack.append(u)
    return order


# ---------- the examples on the cards (used by the tests and figures.py) ----------
G5 = [[2, 3], [1, 4], [1, 4], [2, 3, 5], [4]]              # five nodes: a loop 1-2-4-3 and a tail 4-5
G2 = [[2], [1]]                                            # two nodes: the smallest graph with a back link
OFFICIAL = [[[2, 4], [1, 3], [2, 4], [1, 3]], [[]], []]    # the three official examples


def forgetful_trace(adj, n_steps):
    """The values of the first n_steps copies rung 0 makes, in order (it follows the first neighbour each time)."""
    out = []
    root = build(adj)

    def copy(old):
        out.append(old.val)
        if len(out) >= n_steps:
            raise Runaway(n_steps)
        for nb in old.neighbors:
            copy(nb)

    try:
        copy(root)
    except Runaway:
        pass
    return out


def walk_trace(adj):
    """Events of rung 2 (and rung 1), in order, mirroring clone_graph. Values are original values.
    ("enter", v, "make" | "found")  the call copy(v) starts: a new copy is made, or the old one is found
    ("link", p, c)                  p's copy gets c's copy appended to its neighbours
    ("done", v)                     copy(v) returns"""
    root = build(adj)
    copies, out = {}, []

    def copy(old):
        if old in copies:
            out.append(("enter", old.val, "found"))
            return copies[old]
        out.append(("enter", old.val, "make"))
        new = Node(old.val)
        copies[old] = new
        for nb in old.neighbors:
            c = copy(nb)
            out.append(("link", old.val, nb.val))
            new.neighbors.append(c)
        out.append(("done", old.val))
        return new

    copy(root)
    return out


def list_steps(adj):
    """Entries of the pairs list that clone_list looks at, over the whole run (the repeated work of rung 1)."""
    root = build(adj)
    if root is None:
        return 0
    pairs, steps = [], [0]

    def copy(old):
        for o, n in pairs:
            steps[0] += 1
            if o is old:
                return n
        new = Node(old.val)
        pairs.append((old, new))
        for nb in old.neighbors:
            new.neighbors.append(copy(nb))
        return new

    copy(root)
    return steps[0]


def list_scans(adj):
    """For each call of clone_list, in order: (value, entries looked at, found)."""
    root = build(adj)
    pairs, out = [], []

    def copy(old):
        looked = 0
        for o, n in pairs:
            looked += 1
            if o is old:
                out.append((old.val, looked, True))
                return n
        out.append((old.val, looked, False))
        new = Node(old.val)
        pairs.append((old, new))
        for nb in old.neighbors:
            new.neighbors.append(copy(nb))
        return new

    copy(root)
    return out


def map_steps(adj):
    """Dictionary look-ups made by clone_graph: one per call."""
    return sum(1 for e in walk_trace(adj) if e[0] == "enter")


def complete(n):
    """Every node linked to every other: the most links the rules allow."""
    return [[j for j in range(1, n + 1) if j != i] for i in range(1, n + 1)]

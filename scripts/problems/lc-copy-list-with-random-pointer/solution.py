"""Copy List With Random Pointer (LeetCode 138): every rung of the short.

A linked list whose nodes also carry a "random" pointer, which may point at any node in the list
(itself included) or at nothing. Return a deep copy: brand new nodes with the same values, whose
next and random pointers lead to new nodes in the same pattern. Nothing in the copy points back
into the original.

Facts used: Wikipedia, Object copying (a deep copy duplicates the objects it refers to, too);
Python glossary, "hashable" (objects of user classes are hashable, and compare unequal except with
themselves, so a dictionary keyed by a node never mixes up two nodes with the same value);
GeeksforGeeks, "Clone a Linked List with Random Pointer" (the hash table way, and inserting each copy
right after its original).
"""


class Node:
    def __init__(self, val=0, next=None, random=None):
        self.val = val
        self.next = next
        self.random = random


# Rung 1, the obvious way: build the chain, then find each random target by walking from the front.
def copy_by_walking(head):
    if head is None:
        return None
    new_head = tail = Node(head.val)
    node = head.next
    while node:
        tail.next = Node(node.val)
        tail = tail.next
        node = node.next
    node, copy = head, new_head
    while node:
        if node.random:
            old, new = head, new_head
            while old is not node.random:
                old, new = old.next, new.next
            copy.random = new
        node, copy = node.next, copy.next
    return new_head


# Rung 2, the key idea: a dictionary from each original node to its copy.
def copy_with_map(head):
    new = {}
    node = head
    while node:
        new[node] = Node(node.val)
        node = node.next
    node = head
    while node:
        new[node].next = new.get(node.next)
        new[node].random = new.get(node.random)
        node = node.next
    return new.get(head)


# Rung 3, no dictionary: put each copy right after its original, so node.next is node's copy.
def copy_by_weaving(head):
    node = head
    while node:
        node.next = Node(node.val, node.next)
        node = node.next.next
    node = head
    while node:
        if node.random:
            node.next.random = node.random.next
        node = node.next.next
    dummy = tail = Node(0)
    node = head
    while node:
        copy = node.next
        node.next = copy.next
        tail.next = copy
        tail = copy
        node = node.next
    return dummy.next


# ---------- helpers for the tests and the figures ----------
def build(pairs):
    """The list for [[value, random index or None], ...]. Returns the head, or None."""
    nodes = [Node(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        if r is not None:
            nodes[i].random = nodes[r]
    return nodes[0] if nodes else None


def chain(head):
    """The node objects from head along next."""
    out = []
    while head is not None:
        out.append(head)
        head = head.next
    return out


def to_pairs(head):
    """Back to [[value, random index or None], ...]. Raises if a random leaves the chain."""
    nodes = chain(head)
    index = {id(t): i for i, t in enumerate(nodes)}
    return [[t.val, None if t.random is None else index[id(t.random)]] for t in nodes]


# ---------- the examples on the cards (used by the tests and figures.py) ----------
# Four nodes, two of them with the value 7. Random: 0 -> 2 (ahead), 1 -> nothing, 2 -> itself, 3 -> 1 (back).
EX = [[7, 2], [3, None], [7, 2], [5, 1]]
OFFICIAL = [[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]], [[1, 1], [2, 1]], [[3, None], [3, 0], [3, None]]]


def walk_trace(pairs):
    """Rung 1's random phase: for each node, (index, target index or None, paired steps taken)."""
    head = build(pairs)
    out = []
    for i, node in enumerate(chain(head)):
        steps, target = 0, None
        if node.random:
            old = head
            while old is not node.random:
                old = old.next
                steps += 1
            target = steps
        out.append((i, target, steps))
    return out


def walk_steps(pairs):
    """Paired steps rung 1 takes in total to aim every random."""
    return sum(s for _, _, s in walk_trace(pairs))


def map_trace(pairs):
    """Rung 2: ("make", i) for each copy recorded, then ("wire", i, next index, random index)."""
    n = len(pairs)
    return [("make", i) for i in range(n)] + [("wire", i, i + 1 if i + 1 < n else None, pairs[i][1]) for i in range(n)]


class Counting(dict):
    """A dictionary that counts its writes and look-ups."""

    def __init__(self):
        super().__init__()
        self.writes = self.reads = 0

    def __setitem__(self, k, v):
        self.writes += 1
        super().__setitem__(k, v)

    def __getitem__(self, k):
        self.reads += 1
        return super().__getitem__(k)

    def get(self, k, default=None):
        self.reads += 1
        return super().get(k, default)


def map_counts(pairs):
    """(entries stored, look-ups for next and random) of rung 2: the second pass, counted."""
    head = build(pairs)
    copies = Counting()
    for node in chain(head):
        copies[node] = Node(node.val)
    wire_reads = 0
    for node in chain(head):
        copy = copies[node]
        before = copies.reads
        copy.next = copies.get(node.next)
        copy.random = copies.get(node.random)
        wire_reads += copies.reads - before
    return len(copies), wire_reads


def worst(n):
    """n nodes whose random all point at the last node: the longest walks rung 1 can meet."""
    return [[1, n - 1] for _ in range(n)]


def woven(pairs):
    """The list after step one of rung 3 (values, with a flag for copies), and the original positions."""
    head = build(pairs)
    node = head
    while node:
        node.next = Node(node.val, node.next)
        node = node.next.next
    return [(t.val, i % 2 == 1) for i, t in enumerate(chain(head))]

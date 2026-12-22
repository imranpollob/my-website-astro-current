"""LeetCode 146, LRU Cache: a cache that drops the key used longest ago.

Rungs, each a full working class with get and put:
  1. RowCache: one row of pairs in order of last use. Finding and moving both walk the row.
  2. TableRowCache: a table finds values at once, but keeping the order still walks a row.
  3. LRUCache: the table points at boxes in a two-way chain. Every call is a few steps.
"""


# ---------- rung 1: one row, oldest use first ----------
class RowCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.row = []  # [key, value], oldest use first

    def _take(self, key):
        for i, pair in enumerate(self.row):
            if pair[0] == key:
                return self.row.pop(i)  # later pairs slide up
        return None

    def get(self, key):
        pair = self._take(key)
        if pair is None:
            return -1
        self.row.append(pair)
        return pair[1]

    def put(self, key, value):
        self._take(key)
        self.row.append([key, value])
        if len(self.row) > self.capacity:
            self.row.pop(0)


# ---------- rung 2: a table for values, a row for the order ----------
class TableRowCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.values = {}
        self.order = []  # keys, oldest use first

    def get(self, key):
        if key not in self.values:
            return -1
        self.order.remove(key)  # walks the row
        self.order.append(key)
        return self.values[key]

    def put(self, key, value):
        if key in self.values:
            self.order.remove(key)
        self.values[key] = value
        self.order.append(key)
        if len(self.order) > self.capacity:
            del self.values[self.order.pop(0)]


# ---------- rung 3: a table that points into a two-way chain ----------
class Node:
    def __init__(self, key, value):
        self.key, self.value = key, value
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.nodes = {}  # key -> node
        self.old_end = Node(0, 0)
        self.new_end = Node(0, 0)
        self.old_end.next = self.new_end
        self.new_end.prev = self.old_end

    def unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def add_newest(self, node):
        last = self.new_end.prev
        node.prev = last
        node.next = self.new_end
        last.next = node
        self.new_end.prev = node

    def get(self, key):
        if key not in self.nodes:
            return -1
        node = self.nodes[key]
        self.unlink(node)
        self.add_newest(node)
        return node.value

    def put(self, key, value):
        if key in self.nodes:
            self.unlink(self.nodes[key])
        node = Node(key, value)
        self.nodes[key] = node
        self.add_newest(node)
        if len(self.nodes) > self.capacity:
            oldest = self.old_end.next
            self.unlink(oldest)
            del self.nodes[oldest.key]


# ---------- the bug on the "watch out" card ----------
class ForgetfulCache(LRUCache):
    """put unhooks the oldest box but forgets to remove its key from the table."""

    def put(self, key, value):
        if key in self.nodes:
            self.unlink(self.nodes[key])
        node = Node(key, value)
        self.nodes[key] = node
        self.add_newest(node)
        if len(self.nodes) > self.capacity:
            self.unlink(self.old_end.next)


# ---------- helpers for the tests and the figures ----------
def run(cls, capacity, ops):
    """Run ("get", key) and ("put", key, value) calls. Returns what each get answered."""
    cache = cls(capacity)
    out = []
    for op in ops:
        if op[0] == "get":
            out.append(cache.get(op[1]))
        else:
            cache.put(op[1], op[2])
    return out


def chain(cache):
    """Keys from the oldest use to the newest, read off the forward arrows."""
    keys, node = [], cache.old_end.next
    while node is not cache.new_end:
        keys.append(node.key)
        node = node.next
        assert len(keys) <= 100_000, "the chain loops"
    return keys


def chain_back(cache):
    """The same keys, read off the backward arrows."""
    keys, node = [], cache.new_end.prev
    while node is not cache.old_end:
        keys.append(node.key)
        node = node.prev
        assert len(keys) <= 100_000, "the chain loops"
    return keys[::-1]


def trace_chain(capacity, ops):
    """For each call: (answer, keys oldest to newest afterwards)."""
    cache = LRUCache(capacity)
    out = []
    for op in ops:
        answer = cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
        assert chain(cache) == chain_back(cache) and sorted(chain(cache)) == sorted(cache.nodes)
        out.append((answer, chain(cache)))
    return out


def trace_writes(capacity, ops):
    """For each call, every arrow it changes, as (box, "prev" or "next", new target).

    Boxes are named by key, the guards "old" and "new". A new box's starting None arrows are not counted.
    """
    global Node
    plain, log, names = Node, [], {}

    class Watched(plain):
        def __setattr__(self, field, value):
            if field in ("prev", "next") and value is not None:
                log.append((names.get(id(self), self.key), field, names.get(id(value), value.key)))
            object.__setattr__(self, field, value)

    Node = Watched
    try:
        cache = LRUCache(capacity)
        names = {id(cache.old_end): "old", id(cache.new_end): "new"}
        out = []
        for op in ops:
            log.clear()
            cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
            out.append(list(log))
    finally:
        Node = plain
    return out


def trace_row(capacity, ops, key):
    """Run ops on the row, then look for key as get does: (keys read, keys that slide up)."""
    cache = RowCache(capacity)
    for op in ops:
        cache.get(op[1]) if op[0] == "get" else cache.put(op[1], op[2])
    keys = [k for k, _ in cache.row]
    i = keys.index(key)
    return keys[: i + 1], keys[i + 1 :]

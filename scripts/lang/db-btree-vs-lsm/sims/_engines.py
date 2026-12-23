"""A toy B+tree and a toy leveled LSM tree for one comparison. Labelled toys, not databases.

Both count in the same unit: a page that holds PAGE entries. Both keep their signposts (the
B+tree's upper pages, the LSM tree's per-file index and filters) in memory, so a "page read" means a
page fetched from disk.
"""
import hashlib
from bisect import bisect_left, bisect_right, insort

PAGE = 100


# ---------- B+tree ----------
class Node:
    __slots__ = ("keys", "kids")

    def __init__(self, keys, kids=None):
        self.keys, self.kids = keys, kids  # kids is None for a leaf


class BTree:
    """Entries live in the leaves. A full page splits in two."""

    def __init__(self, cap=PAGE):
        self.cap = cap
        self.root = Node([])

    def path(self, key):
        p, seen = self.root, [self.root]
        while p.kids is not None:
            p = p.kids[bisect_right(p.keys, key)]
            seen.append(p)
        return seen

    def insert(self, key):
        path = self.path(key)
        page, depth = path[-1], len(path) - 1
        insort(page.keys, key)
        while len(page.keys) > self.cap:
            mid = len(page.keys) // 2
            if page.kids is None:
                right = Node(page.keys[mid:])
                up, page.keys = right.keys[0], page.keys[:mid]
            else:
                up = page.keys[mid]
                right = Node(page.keys[mid + 1:], page.kids[mid + 1:])
                page.keys, page.kids = page.keys[:mid], page.kids[:mid + 1]
            if depth == 0:
                self.root = Node([up], [page, right])
                return
            depth -= 1
            parent = path[depth]
            i = parent.kids.index(page)
            parent.keys.insert(i, up)
            parent.kids.insert(i + 1, right)
            page = parent

    def leaves(self, p=None):
        p = p or self.root
        if p.kids is None:
            return [p]
        return [leaf for k in p.kids for leaf in self.leaves(k)]

    def height(self):
        return len(self.path(0))

    def dirty(self, keys):
        """Pages a commit must write after changing these keys: (leaves only, leaves and every
        parent up to the root). The second is what a copy-on-write tree copies."""
        leaves, every = set(), set()
        for k in keys:
            p = self.path(k)
            leaves.add(id(p[-1]))
            every.update(id(n) for n in p)
        return len(leaves), len(every)

    def range_pages(self, keys):
        """Leaf pages read for a run of keys in key order."""
        return len({id(self.path(k)[-1]) for k in keys})


# ---------- Bloom filter ----------
def positions(key, m, k):
    d = hashlib.blake2b(key.to_bytes(8, "big"), digest_size=16).digest()
    a, b = int.from_bytes(d[:8], "big"), int.from_bytes(d[8:], "big") | 1
    return [(a + i * b) % m for i in range(k)]


class File:
    """A sorted file that is never changed."""

    def __init__(self, items):
        self.data = dict(items)
        self.keys = sorted(self.data)
        self.lo, self.hi = self.keys[0], self.keys[-1]
        self._bits = None

    def __len__(self):
        return len(self.keys)

    def maybe(self, key, bits_per_key=10, hashes=7):
        m = len(self) * bits_per_key
        if self._bits is None:
            self._bits = bytearray(m)
            for k in self.keys:
                for p in positions(k, m, hashes):
                    self._bits[p] = 1
        return all(self._bits[p] for p in positions(key, m, hashes))


class LSM:
    """Leveled. Level 1 holds `base` entries and each level under it holds ten times more."""

    def __init__(self, memtable=10 * PAGE, base=40 * PAGE, fanout=10, l0_trigger=4, file_size=10 * PAGE, depth=4):
        self.memtable, self.base, self.fanout = memtable, base, fanout
        self.l0_trigger, self.file_size = l0_trigger, file_size
        self.mem = {}
        self.l0 = []                                  # oldest first; key ranges overlap
        self.levels = [[] for _ in range(depth)]      # sorted, no overlap inside a level
        self.cursor = [None] * depth
        self.log = self.flushed = self.merged = 0     # entries written to disk

    def put(self, key, value):
        self.log += 1
        self.mem[key] = value
        if len(self.mem) >= self.memtable:
            self.l0.append(File(self.mem.items()))
            self.flushed += len(self.mem)
            self.mem = {}
            self.compact()

    def written(self):
        return self.log + self.flushed + self.merged

    def target(self, n):
        return self.base * self.fanout ** n

    def compact(self):
        while True:
            if len(self.l0) >= self.l0_trigger:
                level, inputs, src = 0, list(self.l0), self.l0
            else:
                over = [n for n in range(len(self.levels) - 1) if sum(map(len, self.levels[n])) > self.target(n)]
                if not over:
                    return
                level = over[0] + 1
                src = self.levels[level - 1]
                after = self.cursor[level - 1]
                i = 0 if after is None else bisect_right([f.lo for f in src], after) % len(src)
                inputs = [src[i]]
                self.cursor[level - 1] = src[i].lo
            dst = self.levels[level]
            lo, hi = min(f.lo for f in inputs), max(f.hi for f in inputs)
            below = [f for f in dst if f.lo <= hi and lo <= f.hi]
            merged = {}
            for f in below + inputs:                   # oldest first: the newest value wins
                merged.update(f.data)
            items = sorted(merged.items())
            for f in inputs:
                src.remove(f)
            for f in below:
                dst.remove(f)
            dst.extend(File(items[i:i + self.file_size]) for i in range(0, len(items), self.file_size))
            dst.sort(key=lambda f: f.lo)
            self.merged += len(items)

    def candidates(self, key):
        """Files that could hold key, newest first."""
        out = [f for f in reversed(self.l0) if f.lo <= key <= f.hi]
        for level in self.levels:
            i = bisect_right([f.lo for f in level], key) - 1
            if i >= 0 and key <= level[i].hi:
                out.append(level[i])
        return out

    def read_pages(self, key, filters):
        """Disk pages read to find key, or to learn it is absent."""
        if key in self.mem:
            return 0
        pages = 0
        for f in self.candidates(key):
            if filters and not f.maybe(key):
                continue
            pages += 1
            if key in f.data:
                break
        return pages

    def range_pages(self, keys):
        """Disk pages read for every key in [keys[0], keys[-1]]: each file that overlaps is merged."""
        lo, hi = keys[0], keys[-1]
        pages = 0
        for f in self.l0 + [f for level in self.levels for f in level]:
            if f.lo <= hi and lo <= f.hi:
                i, j = bisect_left(f.keys, lo), bisect_right(f.keys, hi)
                if j > i:
                    pages += (j - 1) // PAGE - i // PAGE + 1
                else:
                    pages += 1                         # the page must be read to see it holds none
        return pages

    def disk_entries(self):
        return sum(map(len, self.l0)) + sum(len(f) for level in self.levels for f in level)

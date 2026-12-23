"""A toy B plus tree: entries live in the leaves, leaves are chained, inner pages hold signposts.

`cap` is the most keys a page may hold. A page that gets one more splits in two:
a leaf split COPIES the right page's first key up, an inner split MOVES its middle key up.
"""
from bisect import bisect_left, bisect_right, insort


class Page:
    def __init__(self, keys, kids=None):
        self.keys = list(keys)
        self.kids = kids          # None for a leaf
        self.next = None          # right neighbour, leaves only

    @property
    def leaf(self):
        return self.kids is None


class Tree:
    def __init__(self, cap, root=None):
        self.cap = cap
        self.root = root or Page([])
        self.chain()

    def chain(self):
        ls = self.leaves()
        for a, b in zip(ls, ls[1:]):
            a.next = b

    def leaves(self, p=None):
        p = p or self.root
        return [p] if p.leaf else [l for k in p.kids for l in self.leaves(k)]

    def path(self, key):
        """Pages read from the root down to the leaf where key belongs."""
        p, seen = self.root, [self.root]
        while not p.leaf:
            p = p.kids[bisect_right(p.keys, key)]
            seen.append(p)
        return seen

    def find(self, key):
        leaf = self.path(key)[-1]
        i = bisect_left(leaf.keys, key)
        return i < len(leaf.keys) and leaf.keys[i] == key

    def insert(self, key):
        """Returns the list of splits as (kind, key that went up, left keys, right keys)."""
        path, events = self.path(key), []
        page = path[-1]
        insort(page.keys, key)
        depth = len(path) - 1
        while len(page.keys) > self.cap:
            mid = len(page.keys) // 2
            if page.leaf:
                right = Page(page.keys[mid:])
                up = right.keys[0]                 # copied: it stays in the leaf
                page.keys = page.keys[:mid]
                right.next, page.next = page.next, right
                kind = "leaf"
            else:
                up = page.keys[mid]                # moved: it leaves this page
                right = Page(page.keys[mid + 1:], page.kids[mid + 1:])
                page.keys, page.kids = page.keys[:mid], page.kids[:mid + 1]
                kind = "inner"
            events.append((kind, up, list(page.keys), list(right.keys)))
            if depth == 0:
                self.root = Page([up], [page, right])
                events.append(("new-root", up, [up], []))
                break
            depth -= 1
            parent = path[depth]
            i = parent.kids.index(page)
            parent.keys.insert(i, up)
            parent.kids.insert(i + 1, right)
            page = parent
        return events

    def height(self):
        return len(self.path(self.leaves()[0].keys[0] if self.root.keys else 0))

    def scan(self, lo, hi):
        """Walk down once, then follow the leaf chain. Returns (keys, leaf pages read)."""
        leaf, out, read = self.path(lo)[-1], [], 0
        while leaf:
            read += 1
            out += [k for k in leaf.keys if lo <= k <= hi]
            if leaf.keys and leaf.keys[-1] >= hi:
                break
            leaf = leaf.next
        return out, read

    def check(self, half=True):
        """Sorted, every leaf at one depth, keys inside their signposts, pages half full (not the root)."""
        depths = set()

        def walk(p, lo, hi, d):
            assert p.keys == sorted(p.keys)
            assert len(p.keys) <= self.cap
            if half and p is not self.root:
                assert len(p.keys) >= self.cap // 2, p.keys
            assert all((lo is None or k >= lo) and (hi is None or k < hi) for k in p.keys), (p.keys, lo, hi)
            if p.leaf:
                depths.add(d)
                return
            assert len(p.kids) == len(p.keys) + 1
            bounds = [lo] + p.keys + [hi]
            for i, k in enumerate(p.kids):
                walk(k, bounds[i], bounds[i + 1], d + 1)

        walk(self.root, None, None, 1)
        assert len(depths) == 1
        chain, leaf = [], self.leaves()[0]
        while leaf:
            chain += leaf.keys
            leaf = leaf.next
        assert chain == sorted(chain) == [k for l in self.leaves() for k in l.keys]
        return chain

"""A toy buffer pool: fixed slots over pages on disk, least recently used eviction, dirty write-back."""
from collections import OrderedDict


class Pool:
    """OrderedDict of page -> dirty flag; the first entry is the least recently used."""

    def __init__(self, slots):
        self.slots = slots
        self.pages = OrderedDict()
        self.written_back = []
        self.hits = self.misses = 0

    def access(self, page, write=False):
        """Return (hit, evicted_page or None, evicted_was_dirty)."""
        if page in self.pages:
            self.hits += 1
            self.pages.move_to_end(page)
            self.pages[page] = self.pages[page] or write
            return True, None, False
        self.misses += 1
        victim = dirty = None
        if len(self.pages) >= self.slots:
            victim, dirty = self.pages.popitem(last=False)
            if dirty:
                self.written_back.append(victim)   # written to disk before the slot is reused
        self.pages[page] = write
        return False, victim, bool(dirty)

    def ring_scan(self, pages, ring_size):
        """A big scan that may only reuse its own few slots (as Postgres does for big sequential scans)."""
        ring = []
        for page in pages:
            if page in self.pages:          # already on the desk: read it, leave its place in the order
                continue
            if len(ring) >= ring_size:
                old = ring.pop(0)
                if old in self.pages:
                    del self.pages[old]
            elif len(self.pages) >= self.slots:
                victim, dirty = self.pages.popitem(last=False)
                if dirty:
                    self.written_back.append(victim)
            self.pages[page] = False
            ring.append(page)

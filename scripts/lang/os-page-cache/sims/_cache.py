"""A toy page cache: file pages kept in spare memory, shared by every program.

Toy only. The order of eviction is least recently used, which is a simplification: the real
kernel's reclaim is more involved. Sizes and counts are made up for the pictures.
"""
import random
from collections import OrderedDict


class PageCache:
    def __init__(self, room):
        self.room = room                 # pages of spare memory
        self.pages = OrderedDict()       # page -> None, least recently used first
        self.disk_reads = 0

    def read(self, page):
        """Return 'memory' or 'disk'."""
        if page in self.pages:
            self.pages.move_to_end(page)
            return "memory"
        self.disk_reads += 1
        if len(self.pages) >= self.room:
            self.pages.popitem(last=False)
        self.pages[page] = None
        return "disk"

    def reboot(self):
        self.pages.clear()               # memory is lost


# ---------- the node's reads: most go to a few busy pages ----------
DB_PAGES, ROOM, PER_BLOCK, HOT, HOT_SHARE = 20_000, 4_000, 200, 1_000, 0.9


def block_reads(rng):
    return [rng.randrange(HOT) if rng.random() < HOT_SHARE else rng.randrange(HOT, DB_PAGES)
            for _ in range(PER_BLOCK)]


def run_block(cache, pages):
    before = cache.disk_reads
    for p in pages:
        cache.read(p)
    return cache.disk_reads - before


def warm_node(seed=7, blocks=300):
    rng = random.Random(seed)
    cache = PageCache(ROOM)
    for _ in range(blocks):
        run_block(cache, block_reads(rng))
    return cache, rng

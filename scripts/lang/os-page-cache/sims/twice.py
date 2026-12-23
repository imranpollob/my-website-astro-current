"""The first read goes to disk and leaves copies; later reads, by any program, find them."""
from _cache import PageCache

PAGES = 2000
cache = PageCache(room=10_000)


def read_all():
    before = cache.disk_reads
    for p in range(PAGES):
        cache.read(("state.db", p))
    return cache.disk_reads - before


first, second = read_all(), read_all()
other = read_all()          # another program, same file: the cache belongs to the kernel
assert (first, second, other) == (PAGES, 0, 0)
assert cache.read(("state.db", 7)) == "memory"
assert cache.read(("other.db", 7)) == "disk"
print(f"pages {PAGES}")
print(f"disk_reads_first {first}")
print(f"disk_reads_second {second}")
print(f"disk_reads_another_program {other}")

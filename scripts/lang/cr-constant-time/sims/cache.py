"""A secret table index leaks through the cache. A toy cache: a 16 entry table in 4 lines of 4 entries."""
ENTRIES, PER_LINE = 16, 4


def lookup_direct(secret, cache):
    cache.add(secret // PER_LINE)          # the line that holds table[secret] is now close


def lookup_all(secret, cache):
    for i in range(ENTRIES):               # touch every entry, keep only the wanted one
        cache.add(i // PER_LINE)


def probe(cache):
    """The observer times each line: 1 for a fast (cached) line, 100 for a slow one. Toy units."""
    return [1 if line in cache else 100 for line in range(ENTRIES // PER_LINE)]


SECRET = 0b1011          # 11
for fn in (lookup_direct, lookup_all):
    seen = set()
    fn(SECRET, seen)
    print(fn.__name__, "probe times", probe(seen))

seen = set()
lookup_direct(SECRET, seen)
fast = [i for i, t in enumerate(probe(seen)) if t == 1]
assert fast == [SECRET // PER_LINE] == [2]
assert f"{fast[0]:02b}" == f"{SECRET:04b}"[:2]
print(f"secret {SECRET} = {SECRET:04b}: the fast line is line {fast[0]}, so the top two bits are {fast[0]:02b}")
# Whatever the secret, the fixed lookup leaves the same cache behind.
states = set()
for s in range(ENTRIES):
    seen = set()
    lookup_all(s, seen)
    states.add(tuple(probe(seen)))
assert states == {(1, 1, 1, 1)}
print("fixed lookup: every secret leaves all 4 lines cached")

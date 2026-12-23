"""Adding a server: hash mod N moves most keys, consistent hashing moves about 1/N."""
from collections import Counter

from _shard import Ring, by_mod

KEYS = [f"key-{i}" for i in range(100_000)]
VNODES = 200
BIG = 10                             # the big run goes from BIG to BIG + 1 servers
SMALL = list(range(12))              # the small picture uses the key's number itself
SMALL_FROM, SMALL_TO = 3, 4


def small():
    return [(k, k % SMALL_FROM, k % SMALL_TO) for k in SMALL]


def servers(n):
    return [f"S{i + 1}" for i in range(n)]


def mod_moved(n):
    return sum(by_mod(k, n) != by_mod(k, n + 1) for k in KEYS) / len(KEYS)


def ring_moved(n):
    old, new = Ring(servers(n), VNODES), Ring(servers(n + 1), VNODES)
    pairs = [(old.owner(k), new.owner(k)) for k in KEYS]
    moved = [(a, b) for a, b in pairs if a != b]
    return len(moved) / len(KEYS), {b for _, b in moved}


def peak(points, n=10):
    """The busiest server's load as a multiple of the average."""
    ring = Ring(servers(n), points)
    load = Counter(ring.owner(k) for k in KEYS)
    return max(load.values()) / (len(KEYS) / n)


if __name__ == "__main__":
    moved_small = sum(a != b for _, a, b in small())
    assert moved_small == 9
    print("12 keys, 3 to 4 servers, mod: %d move" % moved_small)
    for n in (3, BIG):
        m = mod_moved(n)
        r, targets = ring_moved(n)
        assert targets == {f"S{n + 1}"}              # ring: keys only move to the new server
        print("%d to %d servers, 100,000 keys: mod %d percent move, ring %d percent" % (n, n + 1, round(100 * m), round(100 * r)))
        assert abs(m - n / (n + 1)) < 0.01
        assert abs(r - 1 / (n + 1)) < 0.04
    one, many = peak(1), peak(VNODES)
    assert one > 2 and many < 1.2
    print("10 servers, busiest against average: one point each %.1f, %d points each %.2f" % (one, VNODES, many))

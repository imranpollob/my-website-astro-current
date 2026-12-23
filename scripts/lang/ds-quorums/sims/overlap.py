"""Every write group against every read group, for N = 3 and N = 5."""
from fractions import Fraction

from _quorum import groups, servers


def disjoint_share(n, w, r):
    """Share of (write group, read group) pairs with no server in common."""
    ws, rs = groups(servers(n), w), groups(servers(n), r)
    bad = sum(1 for a in ws for b in rs if not a & b)
    return Fraction(bad, len(ws) * len(rs))


for n in (3, 5):
    for w in range(1, n + 1):
        cells = []
        for r in range(1, n + 1):
            share = disjoint_share(n, w, r)
            assert (share == 0) == (w + r > n), (n, w, r)
            cells.append("Y" if share == 0 else "n")
        print(f"N {n} W {w}: " + " ".join(cells))

# Facts on the cards.
assert disjoint_share(5, 3, 3) == 0
assert disjoint_share(5, 2, 2) == Fraction(3, 10)
assert disjoint_share(3, 2, 2) == 0 and disjoint_share(3, 1, 1) > 0
print("five copies, write 2 read 2: disjoint", disjoint_share(5, 2, 2))
print("five copies, write 3 read 3: disjoint", disjoint_share(5, 3, 3))

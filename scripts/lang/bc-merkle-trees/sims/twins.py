"""CVE-2012-2459 with the lists from Bitcoin Core's consensus/merkle.cpp comment."""
from _merkle import equal_pair, h, leaves_of, levels, root, short

six = [f"tx{i}" for i in range(1, 7)]
eight = six + ["tx5", "tx6"]
a, b = leaves_of(six), leaves_of(eight)
assert six != eight and len(a) == 6 and len(b) == 8
ra, rb = levels(a), levels(b)
assert [len(r) for r in ra] == [6, 3, 2, 1] and [len(r) for r in rb] == [8, 4, 2, 1]
assert root(a) == root(b)
assert ra[2] == rb[2]
# Row of three: the third hash is paired with a copy of itself.
assert h(ra[1][2] + ra[1][2]) == ra[2][1] and rb[1][2] == rb[1][3] == ra[1][2]
assert not equal_pair(a) and equal_pair(b)
print("6 items:", short(root(a)), " 8 items:", short(root(b)), " same root")
print("equal pair check flags only the longer list")

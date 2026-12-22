"""Eight toy transactions: the tree, one proof, the climb, and what an edit changes."""
from _merkle import EDITED, MINE, TXS, climb, leaves_of, levels, proof, root, short, verify

leaves = leaves_of(TXS)
rows = levels(leaves)
assert [len(r) for r in rows] == [8, 4, 2, 1]
for r in rows:
    print(" ".join(short(x) for x in r))
top = rows[-1][0]

path = proof(leaves, MINE)
assert len(path) == 3
assert [s for s, _ in path] == ["right", "left", "right"]
assert [x for _, x in path] == [rows[0][3], rows[1][0], rows[2][1]]
steps = climb(leaves[MINE], path)
assert steps == [rows[0][2], rows[1][1], rows[2][0], top]
assert verify(leaves[MINE], path, top)
print("proof for tx3:", " ".join(f"{s}:{short(x)}" for s, x in path))
print("climb:", " ".join(short(x) for x in steps))

# A sibling joined on the wrong side gives another hash.
flipped = [("left", path[0][1])] + path[1:]
assert not verify(leaves[MINE], flipped, top)
print("first sibling on the wrong side:", short(climb(leaves[MINE], flipped)[-1]), "not", short(top))

# Mallory edits tx3: only the hashes on its path change (4 of 15), and no proof sibling.
txs2 = list(TXS)
txs2[MINE] = EDITED
rows2 = levels(leaves_of(txs2))
changed = [(lvl, i) for lvl, r in enumerate(rows) for i, x in enumerate(r) if rows2[lvl][i] != x]
assert changed == [(0, 2), (1, 1), (2, 0), (3, 0)]
assert sum(len(r) for r in rows) == 15
assert [x for _, x in proof(leaves_of(txs2), MINE)] == [x for _, x in path]
assert not verify(leaves_of(txs2)[MINE], path, top)
print("edited tx3:", " ".join(short(rows2[l][i]) for l, i in changed))
print("changed hashes:", len(changed), "of 15")

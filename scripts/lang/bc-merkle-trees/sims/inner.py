"""An inner node passed off as an item, and the RFC 6962 tags that stop it."""
from _merkle import MINE, TXS, h, leaves_of, levels, proof, short, verify

leaves = leaves_of(TXS)
rows = levels(leaves)
top = rows[-1][0]

# Untagged: glue the hashes of tx1 and tx2 and call the 64 bytes a transaction.
fake = rows[0][0] + rows[0][1]
assert len(fake) == 64 and fake.decode("latin-1") not in TXS
assert h(fake) == rows[1][0]
short_path = proof(leaves, 0)[1:]  # the two siblings above that node
assert len(short_path) == 2 and verify(h(fake), short_path, top)
print("untagged: a glued pair passes with", len(short_path), "siblings instead of 3")


def leaf(d):
    return h(b"\x00" + d)


def node(a, b):
    return h(b"\x01" + a + b)


# Tagged: items start with 00, inner nodes with 01.
row = [leaf(t.encode()) for t in TXS]
tagged = [row]
while len(row) > 1:
    row = [node(row[i], row[i + 1]) for i in range(0, len(row), 2)]
    tagged.append(row)
forged = tagged[0][0] + tagged[0][1]
assert leaf(forged) != tagged[1][0]
cur = leaf(forged)
cur = node(cur, tagged[1][1])
cur = node(cur, tagged[2][1])
assert cur != tagged[-1][0]
print("tagged: the same trick fails")

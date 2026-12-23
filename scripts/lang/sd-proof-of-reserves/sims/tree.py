"""The Merkle sum tree: build it, then Alice checks her own line."""
from _toy import CUSTOMERS, build, honest_leaves, leaf, prove, verify

levels = build(honest_leaves())
root = levels[-1][0]
assert root[0] == sum(b for _, b in CUSTOMERS) == 200
assert len(levels) == 4

for d, row in enumerate(levels):
    print("level", d, " ".join(str(s) for s, _ in row))

alice = leaf("Alice", 30)
proof = prove(levels, 0)
ok, why, sums = verify(alice, 0, proof, root)
assert ok and len(proof) == 3
assert [p[0] for p in proof] == [20, 60, 90]    # what Alice gets to see: Bob's 20 and two sums
assert sums == [30, 50, 110, 200]
print("alice siblings", " ".join(str(p[0]) for p in proof))
print("alice sums", " ".join(str(s) for s in sums))
print("alice root", root[1].hex()[:8])

# every real customer passes on the honest tree
for i, (name, bal) in enumerate(CUSTOMERS):
    if name != "empty":
        assert verify(leaf(name, bal), i, prove(levels, i), root)[0], name
# a wrong balance for Alice does not reach the root
assert not verify(leaf("Alice", 3), 0, proof, (173, root[1]))[0]
print("all seven pass")

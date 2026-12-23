"""A silent peer loses its place in a gossipsub mesh. Toy scores, the specification's two rules.

Rule 1 (gossipsub 1.1): at each heartbeat, peers with a negative score are pruned from the mesh.
Rule 2 (gossipsub 1.0): if the mesh holds fewer than D_low peers, add D minus its size new peers.
The score here is a toy: a little for each block delivered, minus the square of the shortfall.
D = 8, D_low = 6, D_high = 12 are Ethereum's consensus-layer values.
"""
D, D_LOW = 8, 6
EXPECTED = 4  # toy: blocks a mesh peer should have delivered in the window
WEIGHT_GOOD, WEIGHT_SHORT = 1.0, -1.0


def score(delivered):
    short = max(EXPECTED - delivered, 0)
    return WEIGHT_GOOD * delivered + WEIGHT_SHORT * short * short


mesh = {"N2": 4, "N3": 4, "N4": 5, "N5": 4, "N6": 5, "N7": 4}  # N1's peers and deliveries
assert len(mesh) == D_LOW and all(score(v) > 0 for v in mesh.values())
history = [(k, score(k)) for k in (4, 2, 0)]  # N3 forwards less and less
for k, s in history:
    print(f"N3 delivered {k} of {EXPECTED}: score {s:+.0f}")
mesh["N3"] = 2  # half of what was expected: the first negative score
pruned = [p for p, k in mesh.items() if score(k) < 0]
for p in pruned:
    del mesh[p]
print("pruned: " + " ".join(pruned))
print(f"mesh size after prune: {len(mesh)}")
added = D - len(mesh) if len(mesh) < D_LOW else 0
print(f"new peers grafted: {added}, mesh size {len(mesh) + added}")
assert pruned == ["N3"] and len(mesh) == 5 and added == 3 and len(mesh) + added == D

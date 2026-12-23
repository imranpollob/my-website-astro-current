"""Alice's node joins: discovery, eight dials, state with proofs, the blocks since, then the mesh."""
import random

from _facts import MAX_BLOCKS, MESH_D, PIVOT_BEHIND, TOY_DIALS

rng = random.Random(7)
N = 1000
book = {i: rng.sample([j for j in range(N) if j != i], 16) for i in range(N)}   # who each node knows (made up)
BOOT = [0, 1, 2]
known, asked, sizes = set(BOOT), set(), [len(BOOT)]
for _ in range(2):                                   # ask everyone known and not yet asked
    for p in sorted(known - asked):
        asked.add(p)
        known |= set(book[p])
    sizes.append(len(known))
assert sizes[0] == 3 and sizes[1] > 30 and sizes[2] > 300
head, pivot = 1000, 1000 - PIVOT_BEHIND
behind = head - pivot
assert behind == 64 and behind <= MAX_BLOCKS          # one request covers the blocks since
print(f"boot {sizes[0]} after_one {sizes[1]} after_two {sizes[2]}")
print(f"dial {TOY_DIALS} head {head} pivot {pivot} since {behind} requests 1 forwards {MESH_D - 1}")

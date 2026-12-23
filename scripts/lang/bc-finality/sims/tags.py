"""latest, safe and finalized on a toy chain: a short reorg moves latest, never finalized."""
from _finality import Chain, SLOTS

chain = Chain()
for _ in range(10):
    chain.end_epoch(range(100))
epoch, slot = chain.epoch, chain.epoch * SLOTS + 20
finalized = chain.finalized * SLOTS
assert chain.finalized == epoch - 2 and 64 <= slot - finalized <= 95

blocks = {n: "a" for n in range(finalized, slot + 1)}
before = (blocks[slot], blocks[finalized])
for n in (slot - 1, slot):
    blocks[n] = "b"  # the two newest blocks are replaced
assert blocks[slot] != before[0] and blocks[finalized] == before[1]

# healthy: finalized jumps a whole epoch at a time while latest steps block by block
jumps = []
for _ in range(3):
    old = chain.finalized
    chain.end_epoch(range(100))
    jumps.append((chain.finalized - old) * SLOTS)
assert jumps == [32, 32, 32]

# stalled: blocks keep coming, finalized does not move
old = chain.finalized
for _ in range(3):
    chain.end_epoch(range(60))
assert chain.finalized <= old + 1
print(f"latest {slot} finalized {finalized} lag {slot - finalized} blocks")
print(f"finalized jumps {jumps}")

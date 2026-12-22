"""Ten nodes split into six and four: what a longest-chain rule does, and what a voting rule does.

A toy: each round one of the ten nodes, chosen at random, adds a block on its side of the split
(equal work per block), so the bigger side tends to build faster.
"""
import random

N, BIG, SMALL, ROUNDS = 10, 6, 4, 10
assert BIG + SMALL == N

rng = random.Random(7)
sides = ["big" if rng.randrange(N) < BIG else "small" for _ in range(ROUNDS)]
big, small = sides.count("big"), sides.count("small")
assert big > small > 0
print(f"nodes {N} split {BIG} {SMALL} rounds {ROUNDS}")
print("order " + " ".join(s[0].upper() for s in sides))
print(f"blocks big {big} small {small}")
# The link returns: every node follows the chain with the most work.
kept, dropped = max(big, small), min(big, small)
print(f"healed kept {kept} dropped {dropped}")

# Voting, with the usual 3f + 1 sizing: at most f faulty, and a decision needs 2f + 1 votes.
f = (N - 1) // 3
quorum = 2 * f + 1
assert N == 3 * f + 1 and quorum == 7
assert BIG < quorum and SMALL < quorum
print(f"voting needs {quorum} of {N}: big side {BIG} decides {'yes' if BIG >= quorum else 'no'}, small side {SMALL} decides {'yes' if SMALL >= quorum else 'no'}")

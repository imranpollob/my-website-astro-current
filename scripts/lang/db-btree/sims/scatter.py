"""One block's inserts: random hashes against numbers that only count up. A toy model."""
import random

from _btree import Tree

CAP, HELD, BLOCK = 100, 100_000, 200


def touched(make):
    """Distinct leaf pages the next BLOCK inserts land on."""
    rng = random.Random(7)
    t = Tree(CAP)
    for i in range(HELD):
        t.insert(make(rng, i))
    leaves, seen, where = t.leaves(), [], []
    order = dict((id(l), n / len(leaves)) for n, l in enumerate(leaves))
    for i in range(HELD, HELD + BLOCK):
        k = make(rng, i)
        leaf = t.path(k)[-1]
        if all(leaf is not s for s in seen):
            seen.append(leaf)
            # position along the bottom of the tree, 0 left to 1 right (pages split off later count as their parent)
            where.append(order.get(id(leaf), 1.0))
        t.insert(k)
    return len(seen), len(leaves), where


HASHES = touched(lambda rng, i: rng.getrandbits(64))
COUNTER = touched(lambda rng, i: i)

if __name__ == "__main__":
    assert HASHES[0] > 0.8 * BLOCK and COUNTER[0] <= 6
    print(f"random hashes: {BLOCK} inserts touched {HASHES[0]} of {HASHES[1]} leaf pages")
    print(f"counting up:   {BLOCK} inserts touched {COUNTER[0]} of {COUNTER[1]} leaf pages")

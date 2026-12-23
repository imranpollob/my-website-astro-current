"""The walk: three bundles arrive one by one, and the best block is rebuilt each time (exact search)."""
from _world import bundle, exact, value

CAP = 10
txs = [bundle("tx1", 2, 2), bundle("tx2", 1, 2)]
bob = bundle("bob", 7, 3, ["P1"])
alice = bundle("alice", 10, 5, ["P1", "P2"])
carol = bundle("carol", 6, 3, ["P2"])

have = list(txs)
steps = []
for b in (bob, alice, carol):
    have.append(b)
    best = exact(have, CAP)
    steps.append(sorted(x.name for x in best))
    print(f"arrives {b.name} block {' '.join(steps[-1])} value {value(best)} gas {sum(x.gas for x in best)}/{CAP}")

assert steps == [["bob", "tx1", "tx2"], ["alice", "tx1", "tx2"], ["bob", "carol", "tx1", "tx2"]]
final = value(exact(have, CAP))
BID = 15
assert final == 16 and BID < final
print(f"final {final} bid {BID} keep {final - BID}")

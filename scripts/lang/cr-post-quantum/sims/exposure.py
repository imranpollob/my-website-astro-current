"""Toy chain: what a quantum attacker who reads the chain and the mempool can see.

It models only one question: has this public key been published? The class is in _chain.py."""

from _chain import Chain

SPENT, LEFT = 5, 3                             # the coins the cards show
c = Chain()
c.pay("alice", "p2pkh", 5)
c.pay("alice", "p2pkh", 3)
c.pay("bob", "p2pkh", 4)
assert c.exposed() == 0                        # hashes only
c.broadcast("alice", 5, change_to="alice")     # reused address
assert "alice" in c.published and c.exposed() == 8   # visible while still waiting
c.confirm()
assert c.exposed() == 3 and "bob" not in c.published   # the 3 left behind stay exposed
print("reused address: after one spend, the remaining 3 coins sit behind a published key")

c.pay("satoshi_old", "p2pk", 50)
c.pay("carol", "p2tr", 2)
assert c.exposed() == 3 + 50 + 2               # the key is in the output itself
print("p2pk and taproot outputs: published from the first moment")

m = Chain()                                    # moving away from an exposed address
m.pay("old", "p2pkh", 9)
m.broadcast("old", 2, change_to="old")
m.confirm()
assert m.exposed() == 7
m.broadcast("old", 0, change_to="fresh")       # sweep: pay nobody else, all 7 go to a fresh address
assert m.exposed() == 7                        # exposed while the move waits
m.confirm()
assert [(o[0], o[2]) for o in m.outputs] == [("fresh", 7)]
assert m.exposed() == 0                        # hidden again until the fresh key signs
print("a full sweep to a fresh address: exposed while it waits, hidden after it confirms")

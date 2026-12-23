"""A transfer delivered early, then re-included by a reorg under a new number: the used list lets both in."""
from _facts import QUORUM
from _far import Far, attest, lock, msg_id

old = lock(7)
# the new branch: someone else's send takes number 7 first, so Alice's same lock becomes number 8
other = lock(7, to="Bob", amount=2)
new = lock(8)
assert (old["to"], old["amount"]) == (new["to"], new["amount"]) and msg_id(old) != msg_id(new)

far = Far()
assert far.deliver(old, attest(old, range(QUORUM))) == "minted"       # delivered before finality
assert far.deliver(new, attest(new, range(QUORUM))) == "minted"       # the used list sees a new id
locked_on_home = new["amount"]
assert far.balance["Alice"] == 10 and locked_on_home == 5

patient = Far()                                                         # waits, so only the final branch exists
assert patient.deliver(other, attest(other, range(QUORUM))) == "minted"
assert patient.deliver(new, attest(new, range(QUORUM))) == "minted"
assert patient.balance["Alice"] == 5

print(f"old number {old['seq']}, new number {new['seq']}")
print(f"delivered early: locked {locked_on_home} minted {far.balance['Alice']}")
print(f"delivered after finality: locked {locked_on_home} minted {patient.balance['Alice']}")

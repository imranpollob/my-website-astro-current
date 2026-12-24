"""Who can read a payment, and what a per-node account list does and does not stop.

Besu's rules as its docs give them: an account list is a file on each node, a node accepts transactions
only from accounts on its list, and one node's list is not enforced in blocks that other nodes produce."""
from _qbft import BANKS

# every validator runs every transaction, so every node stores every payment
ledger = {b: [] for b in BANKS}
payment = ("A", "B", 5)
for b in BANKS:
    ledger[b].append(payment)
assert all(payment in ledger[b] for b in BANKS)
readers = sorted(b for b in BANKS if payment in ledger[b])
print("payment A to B 5m stored by " + " ".join(readers))


def run(contract_blocks):
    """Mallory's account "M" is blocked at Bank A's node, but Bank C's list is out of date."""
    allowed = {b: {"alice", "M"} for b in BANKS}
    for b in BANKS:
        if b != "C":
            allowed[b].discard("M")
    refused_at_a = "M" not in allowed["A"]
    accepted_at_c = "M" in allowed["C"]
    block = ["M"] if accepted_at_c else []             # Bank C's turn to propose
    moved = {}
    for b in BANKS:                                    # every node runs the block; lists are not checked here
        moved[b] = [s for s in block if s not in contract_blocks]
    return refused_at_a, accepted_at_c, moved


a, c, moved = run(contract_blocks=set())
assert a and c and all(moved[b] == ["M"] for b in BANKS)
print(f"node list: refused at A yes, accepted at C yes, moved on {sum(bool(m) for m in moved.values())} of 5 nodes")

a, c, moved = run(contract_blocks={"M"})
assert a and c and all(moved[b] == [] for b in BANKS)
print(f"contract rule: moved on {sum(bool(m) for m in moved.values())} of 5 nodes")

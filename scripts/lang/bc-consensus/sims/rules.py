"""Five nodes, two naive decision rules: wait for every vote, or decide on the first three.

Each node's vote is the payment it heard first. This illustrates the tension that Fischer, Lynch and
Paterson proved in general; it is not their proof.
"""
from itertools import permutations

VOTES = {"N1": "Bob", "N2": "Bob", "N3": "Carol", "N4": "Carol", "N5": "Bob"}
NODES = sorted(VOTES)


def majority(senders) -> str:
    got = [VOTES[s] for s in senders]
    assert len(got) % 2 == 1
    return max(("Bob", "Carol"), key=got.count)


def wait_for_all(arrived):
    return majority(arrived) if len(arrived) == len(NODES) else None


def first_three(arrived):
    return majority(arrived[:3]) if len(arrived) >= 3 else None


counts = [list(VOTES.values()).count(c) for c in ("Bob", "Carol")]
assert counts == [3, 2]
print(f"heard first: bob {counts[0]} carol {counts[1]}")
for node in NODES:
    print(f"node {node} heard {VOTES[node]}")

# Nobody crashes: waiting for all works, and every order gives the same answer.
assert {wait_for_all(list(o)) for o in permutations(NODES)} == {"Bob"}
print("wait for all, no crash: Bob")

# One node crashes: its vote never arrives, so no order of the rest ever decides.
for dead in NODES:
    alive = [n for n in NODES if n != dead]
    assert all(wait_for_all(list(o)) is None for o in permutations(alive))
print("wait for all, one crash: never decides")

# Decide on the first three: two nodes that hear in different orders can disagree.
ORDERS = {"N1": ["N1", "N2", "N3", "N4", "N5"], "N4": ["N4", "N3", "N1", "N5", "N2"]}
for node, order in ORDERS.items():
    print(f"first three at {node}: {' '.join(order[:3])} decides {first_three(order)}")
assert first_three(ORDERS["N1"]) == "Bob" and first_three(ORDERS["N4"]) == "Carol"

"""Who is shown what when one trade commits. A toy of Canton's privacy rules (see _ledger.py)."""
import random

from _ledger import Action, Contract, informees, parties, projection, records_seen, shown, stored, walk, apply
from _trade import A, B, BONDS, C, CUST, EVERYONE, PRICE, holding, offer, trade

tx = trade(holding("held-B", B, BONDS))

print("actions", ", ".join(n.name for n, _ in walk(tx)))
for p in EVERYONE:
    print("shown", p, "|", ", ".join(shown(tx, parties(p))) or "nothing")

whole = [n.name for n, _ in walk(tx)]
assert shown(tx, parties(A)) == whole and shown(tx, parties(B)) == whole
assert shown(tx, parties(CUST)) == ["move bonds", "new bond record"]
assert shown(tx, parties(C)) == []

# The custodian learns who now owns the bonds, and nothing about the price.
cust_facts = {k for c in records_seen(tx, parties(CUST)) for k, _ in c.facts}
assert cust_facts == {"bonds", "owner"}
assert any(dict(c.facts).get("price") == PRICE for c in records_seen(tx, parties(A)))
print("custodian learns price no")

# Live records on each node, before and after. Each party runs its own node.
before = {"held-B": holding("held-B", B, BONDS), "offer": offer("offer")}
after = apply(before, tx, "committed")
for label, active in (("before", before), ("after", after)):
    for p in EVERYONE:
        print("stored", label, p, "|", ", ".join(stored(active, parties(p))) or "nothing")
assert stored(before, parties(CUST)) == ["held-B"]
assert stored(before, parties(B)) == ["held-B", "offer"]
assert stored(before, parties(A)) == ["offer"]
assert stored(before, parties(C)) == [] and stored(after, parties(C)) == []
assert stored(after, parties(A)) == ["held-A", "pay"]
assert stored(after, parties(CUST)) == ["held-A"]
assert stored(after, parties(B)) == ["pay"]
assert all(any(c.signatories | c.observers for c in active.values()) for active in (before, after))

# What each node is sent: every view with a node it witnesses. The synchronizer sees the addresses only.
for n, witnesses in walk(tx):
    print("sent", n.name, "| to", ", ".join(sorted(witnesses)))
    assert C not in witnesses

# The rule holds on random trees too: an action is shown to a party exactly when the party witnesses it.
rng = random.Random(7)


def pick():
    return frozenset(p for p in EVERYONE if rng.random() < 0.3)


def random_action(depth, ids):
    ids.append(len(ids))
    name = f"n{ids[-1]}"
    kind = rng.choice(["create", "exercise", "peek", "fetch"])
    kids = ()
    if kind in ("exercise", "peek") and depth < 3:
        kids = tuple(random_action(depth + 1, ids) for _ in range(rng.randrange(3)))
    return Action(name, kind, Contract(name, pick(), pick()), pick(), pick(), kids)


checks = 0
for _ in range(2000):
    t = random_action(0, [])
    for p in EVERYONE:
        want = [n.name for n, witnesses in walk(t) if p in witnesses]
        assert shown(t, parties(p)) == want
        checks += 1
print("random trees checked", checks)

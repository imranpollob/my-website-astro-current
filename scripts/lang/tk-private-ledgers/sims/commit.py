"""Who has to say yes, and what one no does. A toy of the confirmation rules (see _ledger.py)."""
from _ledger import Action, Contract, apply, confirmers, decide, parties, required, shown, walk
from _trade import A, B, BONDS, C, CUST, holding, offer, trade

tx = trade(holding("held-B", B, BONDS))
start = {"held-B": holding("held-B", B, BONDS), "offer": offer("offer")}

for n, _ in walk(tx):
    print("confirm", n.name, "|", ", ".join(sorted(confirmers(n))))
assert required(tx) == parties(A, B, CUST) and C not in required(tx)
print("required", ", ".join(sorted(required(tx))))

yes = {A: "yes", B: "yes", CUST: "yes"}
for label, answers in (("all yes", yes), ("custodian says no", {**yes, CUST: "no"}),
                       ("custodian silent", {A: "yes", B: "yes"})):
    verdict = decide(tx, answers)
    live = apply(start, tx, verdict)
    print("case", label, "|", verdict, "|", ", ".join(sorted(live)))
    if verdict == "committed":
        assert sorted(live) == ["held-A", "pay"]
    else:
        assert live == start  # neither leg happened
assert decide(tx, yes) == "committed"
assert decide(tx, {**yes, CUST: "no"}) == decide(tx, {A: "yes", B: "yes"}) == "rejected"

# An observer is sent the record, but its yes is not needed.
note = Contract("loan", parties(A, B), parties("auditor"))
made = Action("make loan", "create", note)
assert shown(made, parties("auditor")) == ["make loan"]
assert "auditor" not in required(made)
assert decide(made, {A: "yes", B: "yes"}) == "committed"
print("case auditor silent |", decide(made, {A: "yes", B: "yes"}), "| auditor is shown the record")

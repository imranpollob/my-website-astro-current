"""A trade can show a record to someone it never named. A toy of divulgence (see _ledger.py)."""
from _ledger import parties, records_seen, shown
from _trade import A, B, BONDS, CUST, POSITION, holding, split, trade


def bond_counts(tx, who):
    return sorted(dict(c.facts)["bonds"] for c in records_seen(tx, parties(who)) if "owner" in dict(c.facts))


# Bank B keeps all its bonds in one record and sells ten from it.
big = holding("pos-B", B, POSITION)
tx = trade(big)
assert A not in big.signatories | big.observers
assert "move bonds" in shown(tx, parties(A))
print("one record | bank A sees bond records of", bond_counts(tx, A))
assert bond_counts(tx, A) == [BONDS, POSITION - BONDS, POSITION]

# Bank B first splits off ten, in a transaction Bank A is no part of.
cut = split(big)
assert shown(cut, parties(A)) == []
assert shown(cut, parties(CUST)) and shown(cut, parties(B))
ten = cut.children[0].contract
tx2 = trade(ten)
print("split first | bank A sees bond records of", bond_counts(tx2, A))
assert bond_counts(tx2, A) == [BONDS, BONDS]  # the record spent and the record created
assert POSITION not in bond_counts(tx2, A) and POSITION - BONDS not in bond_counts(tx2, A)
print("split step | bank A is shown", shown(cut, parties(A)) or "nothing")

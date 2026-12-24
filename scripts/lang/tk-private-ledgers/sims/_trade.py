"""The worked example: Bank A buys ten bonds from Bank B for ten million dollars.

A custodian keeps the bond records, and Bank C uses the same ledger. Each party runs its own node.
"""
from _ledger import Action, Contract, parties

A, B, CUST, C = "bankA", "bankB", "custodian", "bankC"
EVERYONE = (A, B, CUST, C)
BONDS, PRICE, POSITION = 10, 10_000_000, 500


def holding(cid, owner, qty):
    # Signed by the custodian; the owner observes it and controls its moves.
    return Contract(cid, parties(CUST), parties(owner), (("bonds", qty), ("owner", owner)))


def offer(cid):
    return Contract(cid, parties(B), parties(A), (("bonds", BONDS), ("price", PRICE)))


def payment():
    return Contract("pay", parties(A), parties(B), (("price", PRICE),))


def trade(source):
    """Bank A accepts Bank B's offer. The bonds come out of the record `source`."""
    qty = dict(source.facts)["bonds"]
    creates = [Action("new bond record", "create", holding("held-A", A, BONDS))]
    if qty > BONDS:
        creates.append(Action("change record", "create", holding("change-B", B, qty - BONDS)))
    move = Action("move bonds", "exercise", source, actors=parties(B), children=tuple(creates))
    pay = Action("record payment", "create", payment())
    return Action("accept offer", "exercise", offer("offer"), actors=parties(A), children=(move, pay))


def split(source):
    """Bank B cuts a ten-bond record out of its position, in its own earlier transaction."""
    qty = dict(source.facts)["bonds"]
    return Action("split", "exercise", source, actors=parties(B), children=(
        Action("ten", "create", holding("ten-B", B, BONDS)),
        Action("rest", "create", holding("rest-B", B, qty - BONDS)),
    ))

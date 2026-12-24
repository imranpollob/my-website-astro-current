"""A toy of party-based visibility, after the Canton ledger model. Not Canton: no Daml, no cryptography.

Rules copied from https://docs.canton.network/overview/reference/ledger-model/privacy
  informees of an action, by kind:
    create: signatories, observers
    consuming exercise: signatories, observers, actors, choice observers
    non-consuming exercise: signatories, actors, choice observers
    fetch: signatories, actors
  witnesses of a node: informees of the node and of every node above it
  projection for a set of parties: keep an action (with its whole subtree) if one of them is an informee of
    its root; otherwise look at its children
Required confirmers (same site, "required confirmers"): signatories for a create; signatories and actors
for an exercise or fetch. Contract observers do not confirm.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Contract:
    cid: str
    signatories: frozenset
    observers: frozenset = frozenset()
    facts: tuple = ()  # what a reader of the record learns, as (name, value) pairs


@dataclass(frozen=True)
class Action:
    name: str
    kind: str  # "create" | "exercise" | "peek" (non-consuming exercise) | "fetch"
    contract: Contract  # the record created, or the input record used
    actors: frozenset = frozenset()
    choice_observers: frozenset = frozenset()
    children: tuple = ()


def parties(*names):
    return frozenset(names)


def informees(a: Action) -> frozenset:
    c = a.contract
    if a.kind == "create":
        return c.signatories | c.observers
    if a.kind == "exercise":
        return c.signatories | c.observers | a.actors | a.choice_observers
    if a.kind == "peek":
        return c.signatories | a.actors | a.choice_observers
    if a.kind == "fetch":
        return c.signatories | a.actors
    raise ValueError(a.kind)


def confirmers(a: Action) -> frozenset:
    if a.kind == "create":
        return a.contract.signatories
    return a.contract.signatories | a.actors


def walk(a: Action, above: frozenset = frozenset()):
    """Yield every node with its witnesses."""
    seen_by = above | informees(a)
    yield a, seen_by
    for child in a.children:
        yield from walk(child, seen_by)


def projection(a: Action, who: frozenset) -> list:
    """The forest of subtrees that the parties in who are shown."""
    if informees(a) & who:
        return [a]
    return [kept for child in a.children for kept in projection(child, who)]


def shown(tx: Action, who: frozenset) -> list:
    """Names of the actions in the projection, in order."""
    return [n.name for root in projection(tx, who) for n, _ in walk(root)]


def records_seen(tx: Action, who: frozenset) -> list:
    """Every record a reader learns about: the records created or used by the actions shown."""
    out = []
    for root in projection(tx, who):
        for n, _ in walk(root):
            if n.contract not in out:
                out.append(n.contract)
    return out


def required(tx: Action) -> frozenset:
    return frozenset().union(*(confirmers(n) for n, _ in walk(tx)))


def decide(tx: Action, answers: dict) -> str:
    """One verdict for the whole transaction. A missing answer is a timeout."""
    for p in sorted(required(tx)):
        if answers.get(p) != "yes":
            return "rejected"
    return "committed"


def apply(active: dict, tx: Action, verdict: str) -> dict:
    """The set of live records after the verdict."""
    if verdict != "committed":
        return dict(active)
    out = dict(active)
    for n, _ in walk(tx):
        if n.kind == "create":
            out[n.contract.cid] = n.contract
        elif n.kind == "exercise":
            del out[n.contract.cid]
    return out


def stored(active: dict, who: frozenset) -> list:
    """The live records a party is a stakeholder of."""
    return sorted(cid for cid, c in active.items() if (c.signatories | c.observers) & who)

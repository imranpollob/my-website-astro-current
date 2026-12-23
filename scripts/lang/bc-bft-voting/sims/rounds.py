"""The traces the cards walk through, run on Algorithm 1 (see _tm.py)."""
from _tm import N, NAMES, NIL, QUORUM, Net, proposer


def happy():
    """V1 proposes A, everyone is honest, nothing is lost."""
    net = Net()
    net.start()
    net.deliver(lambda s, d, m: m[0] == "proposal")
    net.deliver(lambda s, d, m: m[0] == "prevote")
    assert all(n.count(n.prevotes, 0, "A") >= QUORUM for n in net.nodes.values())
    assert all(n.locked == "A" and n.decision is None for n in net.nodes.values())
    net.deliver()
    assert set(net.decisions().values()) == {"A"}
    return net


def puzzle():
    """Mallory runs V2. Only V1 hears enough precommits for A in round 0."""
    net = Net(liars=["V2"])
    v1, v3, v4 = (net.nodes[v] for v in ("V1", "V3", "V4"))
    net.start()
    net.deliver(lambda s, d, m: m[0] == "proposal")
    net.lie("V1", "prevote", 0, "A")
    net.lie("V3", "prevote", 0, "A")
    # V1 and V3 see each other's prevotes (and Mallory's). V4's messages are slow.
    net.deliver(lambda s, d, m: m[0] == "prevote" and d in ("V1", "V3") and s != "V4")
    assert v1.locked == "A" and v3.locked == "A" and v4.locked is None
    net.lie("V1", "precommit", 0, "A")
    net.deliver(lambda s, d, m: m[0] == "precommit" and d == "V1")
    assert v1.decision == "A" and v3.decision is None and v4.decision is None
    assert sorted(v1.precommits[0]) == ["V1", "V2", "V3"]
    # Round 0 runs out for V3 and V4: V4 never saw three prevotes, so it precommits nil.
    net.lie("V4", "prevote", 0, NIL)
    net.deliver(lambda s, d, m: m[0] == "prevote" and d == "V4" and s in ("V2", "V3"))
    net.fire("V4", "prevote", 0)
    # The honest precommits arrive. Mallory sent its own precommit to V1 only.
    net.deliver(lambda s, d, m: m[0] == "precommit" and m[1] == 0 and s != "V2")
    seen = {v: net.nodes[v].count(net.nodes[v].precommits, 0, "A") for v in ("V1", "V3", "V4")}
    assert seen == {"V1": 3, "V3": 2, "V4": 2} and v3.decision is None and v4.decision is None
    for v in ("V3", "V4"):
        net.fire(v, "precommit", 0)
    assert v3.round == v4.round == 1 and proposer(1) == "V2"
    # Round 1: Mallory proposes B.
    for d in ("V3", "V4"):
        net.lie(d, "proposal", 1, "B")
        net.lie(d, "prevote", 1, "B")
    net.deliver(lambda s, d, m: m[1] == 1)
    assert v3.refused == [(1, "B")] and v3.prevotes[1]["V3"] == NIL and v4.prevotes[1]["V4"] == "B"
    b_votes = v4.count(v4.prevotes, 1, "B")
    assert b_votes == 2 < QUORUM and v3.decision is None and v4.decision is None
    stuck = {"b_votes": b_votes, "locked": v3.locked, "seen": seen}
    # Honest nodes pass signed votes on: Mallory's precommit for A reaches V3 and V4 late.
    for d in (v3, v4):
        d.receive("V2", ("precommit", 0, "A"))
    assert set(net.decisions().values()) == {"A"}, net.decisions()
    return stuck


def one_vote():
    """A toy protocol with a single vote and no lock: three votes commit."""
    decided, seen = {}, {}
    seen[0] = {"V1": "A", "V3": "A", "V2": "A"}           # only V1 receives all three in time
    decided["V1"] = "A"
    seen[1] = {"V2": "B", "V3": "B", "V4": "B"}           # round 1: nobody remembers anything
    for v in ("V3", "V4"):
        decided[v] = "B"
    assert sum(x == "A" for x in seen[0].values()) >= QUORUM
    assert sum(x == "B" for x in seen[1].values()) >= QUORUM
    assert decided["V1"] != decided["V3"]
    return decided


def newer_polka():
    """Only V1 sees three prevotes for A. Nothing is committed. A newer polka moves the lock."""
    net = Net(liars=["V2"])
    v1, v3, v4 = (net.nodes[v] for v in ("V1", "V3", "V4"))
    net.start()
    net.deliver(lambda s, d, m: m[0] == "proposal")
    net.lie("V1", "prevote", 0, "A")
    net.deliver(lambda s, d, m: m[0] == "prevote" and d == "V1" and s != "V4")
    assert v1.locked == "A" and v3.locked is None and v4.locked is None
    # V3 and V4 see too few A prevotes in time, and precommit nil.
    for d in ("V3", "V4"):
        net.lie(d, "prevote", 0, NIL)
    net.deliver(lambda s, d, m: m[0] == "prevote" and m[1] == 0 and {s, d} <= {"V3", "V4"})
    net.deliver(lambda s, d, m: s == "V2" and d in ("V3", "V4") and m[0] == "prevote")
    for v in ("V3", "V4"):
        net.fire(v, "prevote", 0)
        net.lie(v, "precommit", 0, NIL)
    net.deliver(lambda s, d, m: m[0] == "precommit" and m[1] == 0)
    assert all(n.decision is None for n in net.nodes.values())
    net.fire("V1", "precommit", 0)
    for v in ("V3", "V4"):
        net.fire(v, "precommit", 0)
    for d in ("V1", "V3", "V4"):
        net.lie(d, "proposal", 1, "B")
        net.lie(d, "prevote", 1, "B")
    net.deliver(lambda s, d, m: m[1] == 1 and m[0] == "proposal")
    assert v1.prevotes[1]["V1"] == NIL, "V1 is still locked on A when B arrives"
    net.deliver(lambda s, d, m: m[1] == 1 and m[0] == "prevote")
    assert v1.locked == "B" and v1.locked_round == 1
    net.deliver(lambda s, d, m: m[1] == 1)
    for d in ("V1", "V3", "V4"):
        net.lie(d, "precommit", 1, "B")
    net.deliver(lambda s, d, m: m[1] == 1)
    assert set(net.decisions().values()) == {"B"}
    return net


def two_blocks_one_liar():
    """Mallory's V2 proposes in round 1. Try every way of splitting the honest validators."""
    honest = ["V1", "V3", "V4"]
    splits = []
    for mask in range(8):
        told = {v: "A" if mask >> i & 1 else "B" for i, v in enumerate(honest)}
        tally = {v: {x: sum(t == x for t in told.values()) + (told[v] == x) for x in "AB"} for v in honest}
        both = any(tally[v]["A"] >= QUORUM for v in honest) and any(tally[v]["B"] >= QUORUM for v in honest)
        assert not both
        splits.append(told)
    # The split on the card: A to V1 and V3, B to V4.
    net = Net(liars=["V2"])
    for n in net.nodes.values():
        n.round = 1
        n.step = "propose"
    for d, x in (("V1", "A"), ("V3", "A"), ("V4", "B")):
        net.lie(d, "proposal", 1, x)
        net.lie(d, "prevote", 1, x)
    net.deliver()
    a = net.nodes["V1"].count(net.nodes["V1"].prevotes, 1, "A")
    b = net.nodes["V4"].count(net.nodes["V4"].prevotes, 1, "B")
    assert (a, b) == (3, 2) and net.nodes["V4"].locked is None
    return len(splits), a, b


def silent():
    """The proposer of round 0 is offline."""
    net = Net(liars=["V1"])                                   # V1 sends nothing at all
    net.start()
    for n in net.nodes.values():
        net.fire(n.name, "propose", 0)
    net.deliver()
    assert all(n.precommits[0][n.name] == NIL for n in net.nodes.values())
    for n in net.nodes.values():
        net.fire(n.name, "precommit", 0)
    net.deliver()
    assert set(net.decisions().values()) == {"B"} and proposer(1) == "V2"
    assert {n.decided_round for n in net.nodes.values()} == {1}
    return net


def two_liars():
    """Mallory runs V2 and V4, half the voting power. The chain splits."""
    net = Net(liars=["V2", "V4"])
    for n in net.nodes.values():
        n.round, n.step = 1, "propose"
    for d, x in (("V1", "A"), ("V3", "B")):
        net.lie(d, "proposal", 1, x, src="V2")
        for liar in ("V2", "V4"):
            net.lie(d, "prevote", 1, x, src=liar)
            net.lie(d, "precommit", 1, x, src=liar)
    net.deliver(lambda s, d, m: s in ("V2", "V4"))           # the honest two cannot reach each other yet
    assert net.decisions() == {"V1": "A", "V3": "B"}
    return net.decisions()


if __name__ == "__main__":
    order = [proposer(r) for r in range(8)]
    assert order == NAMES * 2
    print("validators", N, "quorum", QUORUM)
    print("proposer by round", " ".join(order[:4]))
    print("happy path decisions", happy().decisions())
    s = puzzle()
    print("puzzle: V3 locked on", s["locked"], "| prevotes for B:", s["b_votes"], "of", QUORUM, "needed | all honest end on A")
    print("one vote, no lock:", one_vote())
    print("newer polka:", newer_polka().decisions())
    n, a, b = two_blocks_one_liar()
    print("one liar, splits tried:", n, "| never two polkas | card split: A", a, "B", b)
    print("silent V1:", silent().decisions(), "in round 1")
    print("two liars:", two_liars())

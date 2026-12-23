"""The walks the cards draw, stepped through the toy Raft and asserted.

S1 to S5 are five sequencers. A log entry is (term, block number). Block names are the cards' labels.
"""
from _toy import FOLLOWER, LEADER, Node

ALL = (1, 2, 3, 4, 5)


def cluster(**kw):
    return {i: Node(i, 5, **kw) for i in ALL}


def flow(nodes, src, out, reach=ALL):
    """Deliver messages, and their replies, among the servers in reach until it goes quiet."""
    queue = [(src, dst, msg) for dst, msg in out]
    replies = []
    while queue:
        s, d, msg = queue.pop(0)
        if s not in reach or d not in reach:
            continue
        if msg[0] == "vote":
            replies.append((s, msg[3]))
        more, _ = nodes[d].receive(msg)
        queue += [(d, dst, m) for dst, m in more]
    return replies


def elect(nodes, who, reach=ALL):
    """One election. Returns {voter: said yes} for the replies that came back."""
    return dict(flow(nodes, who, nodes[who].start_election(), reach))


def beat(nodes, who, reach=ALL):
    flow(nodes, who, nodes[who].heartbeats(), reach)


def add(nodes, who, block, reach=ALL):
    flow(nodes, who, nodes[who].submit(block), reach)
    beat(nodes, who, reach)  # followers learn the commit index from the next heartbeat


def logs(nodes):
    return {i: [b for _, b in n.log] for i, n in nodes.items()}


def walk():
    s = cluster()
    out = {}
    elect(s, 1)
    for block in (101, 102):
        add(s, 1, block)
    assert all(s[i].log == [(1, 101), (1, 102)] and s[i].commit == 2 for i in ALL)
    # S1 stops. S3's wait ends first.
    votes = elect(s, 3, reach=(2, 3, 4, 5))
    assert votes == {2: True, 4: True, 5: True} and s[3].role == LEADER and s[3].term == 2
    out["election_votes"] = votes
    # S3 adds a block. S2 stores it (two of five), then S4 (three of five).
    msgs = dict(s[3].submit(103))
    for who, expect_commit in ((2, 2), (4, 3)):
        flow(s, 3, [(who, msgs[who])], reach=(2, 3, 4))
        assert s[3].commit == expect_commit, (who, s[3].commit)
    beat(s, 3, reach=(2, 3, 4))
    assert [len(s[i].log) for i in ALL] == [2, 3, 3, 3, 2]
    out["after_commit"] = logs(s)
    # S1 comes back and catches up. Then the cable is cut: S3 and S4 on one side.
    s[1].restart()
    beat(s, 3, reach=(1, 2, 3, 4))
    assert [b for _, b in s[1].log] == [101, 102, 103] and s[1].role == FOLLOWER
    left, right = (3, 4), (1, 2, 5)
    add(s, 3, 104, reach=left)
    assert s[3].commit == 3 and s[4].log[-1] == (2, 104) and s[3].role == LEADER
    votes = elect(s, 2, reach=right)
    assert votes == {1: True, 5: True} and s[2].role == LEADER and s[2].term == 3
    out["cut_votes"] = votes
    add(s, 2, 204, reach=right)  # another block at the same height, from the new term
    assert s[2].commit == 4 and s[1].log[-1] == (3, 204) and s[5].log[-1] == (3, 204)
    assert s[3].commit == 3 and s[3].role == LEADER  # the old leader still thinks it leads
    out["during_cut"] = logs(s)
    # The cable heals. S3 speaks with term 2 and is told the term is 3.
    replies = []
    for dst, msg in s[3].heartbeats():
        if dst == 2:
            more, _ = s[2].receive(msg)
            replies += more
    (to, msg), = replies
    assert to == 3 and msg[1] == 3 and msg[3] is False
    s[3].receive(msg)
    assert s[3].role == FOLLOWER and s[3].term == 3
    beat(s, 2)
    beat(s, 2)
    assert all(s[i].log == s[2].log and s[i].commit == 4 for i in ALL)
    out["healed"] = logs(s)
    return out


def stale_candidate():
    """S5 missed block 103, which is committed. Then the leader dies and S5's wait ends first."""
    s = cluster()
    elect(s, 1)
    for block in (101, 102):
        add(s, 1, block)
    elect(s, 3, reach=(2, 3, 4, 5))
    add(s, 3, 103, reach=(1, 2, 3, 4))  # S1 is back up; only S5 misses it
    assert [len(s[i].log) for i in ALL] == [3, 3, 3, 3, 2]
    votes = elect(s, 5, reach=(1, 2, 4, 5))
    assert votes == {1: False, 2: False, 4: False} and s[5].role != LEADER
    return votes


def figure8(own_term_rule, then_more):
    """The Raft paper's Figure 8. A block from term 2 reaches three servers in term 4, then S5 asks to lead."""
    s = cluster(current_term_only=own_term_rule)
    for n in s.values():
        n.term, n.log = 1, [(1, 1)]
    elect(s, 1, reach=(1, 2, 3))
    flow(s, 1, [(d, m) for d, m in s[1].submit(2) if d == 2], reach=(1, 2))      # (a) on S1 and S2
    elect(s, 5, reach=(3, 4, 5))                                                  # term 2: S3 has voted
    votes = elect(s, 5, reach=(3, 4, 5))                                          # (b) S5 leads term 3
    assert s[5].role == LEADER and s[5].term == 3 and votes == {3: True, 4: True}
    s[5].submit(3)                                                                # its block stays on S5
    s[1].restart()
    elect(s, 1, reach=(1, 2, 3))                                                  # term 3: S3 has voted
    elect(s, 1, reach=(1, 2, 3))                                                  # (c) S1 leads term 4
    assert s[1].role == LEADER and s[1].term == 4
    beat(s, 1, reach=(1, 2, 3))
    beat(s, 1, reach=(1, 2, 3))
    assert [s[i].log for i in (1, 2, 3)] == [[(1, 1), (2, 2)]] * 3
    if then_more:                                                                 # (e) a block from term 4
        assert s[1].commit < 2                                                    # term 2 copies alone do not count
        add(s, 1, 4, reach=(1, 2, 3))
        assert s[1].commit == 3
    old_committed = s[1].commit >= 2
    s[5].restart()
    elect(s, 5, reach=(2, 3, 4, 5))
    votes = elect(s, 5, reach=(2, 3, 4, 5))                                       # (d) S5 asks again
    won = s[5].role == LEADER
    if won:
        beat(s, 5, reach=(2, 3, 4, 5))
        beat(s, 5, reach=(2, 3, 4, 5))
    lost = s[2].log[1] != (2, 2)
    return {"old_committed": old_committed, "s5_won": won, "votes": votes, "lost": lost}


W = walk()
STALE = stale_candidate()
NAIVE = figure8(False, False)
RIGHT = figure8(True, False)
SAFE = figure8(True, True)

assert NAIVE["old_committed"] and NAIVE["s5_won"] and NAIVE["lost"]     # counting copies lost a "committed" block
assert not RIGHT["old_committed"] and RIGHT["s5_won"] and RIGHT["lost"]  # it was never committed, so nothing broke
assert SAFE["old_committed"] and not SAFE["s5_won"] and not SAFE["lost"]

print("walk: S3 wins term 2 with votes from S2, S4 and S5")
print("walk: block 103 is committed once S4 stores it, three of five")
print("cut: S3 keeps block 104 uncommitted on two, S2 wins term 3 and commits its own block on three")
print("heal: S3 hears term 3, steps down, and its block 104 is replaced")
print(f"stale: S5 asks without block 103 and gets {sum(STALE.values())} other votes")
print("figure 8, counting old blocks: called committed, then overwritten")
print("figure 8, Raft's rule: on three servers but not committed, then overwritten")
print("figure 8, after one block of term 4 reaches three: S5 cannot win")

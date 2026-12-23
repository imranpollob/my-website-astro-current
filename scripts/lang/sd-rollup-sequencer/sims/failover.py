"""Toy sequencer failover: a ping-based standby, against three nodes with a majority rule.

A simplified leader election in the style of Raft. Links can be cut and nodes can stop.
A block is published only after the leader has stored it on a majority.
"""
import random

# ---------- 1. two nodes, and the standby takes over when pings stop ----------
chain_a, chain_b = ["g"], ["g"]
link_up, standby_active = False, False      # only the cable between them is cut
if not link_up:                             # the standby hears no pings
    standby_active = True
chain_a.append("A1 alice")                  # the first one never stopped
if standby_active:
    chain_b.append("B1 bob")
assert chain_a[1] != chain_b[1] and len(chain_a) == len(chain_b)   # two histories at one height
print(f"ping standby: block 1 is {chain_a[1]} and also {chain_b[1]}")


# ---------- 2. three nodes, majority ----------
class Node:
    def __init__(self):
        self.term, self.voted, self.log, self.up, self.leading = 0, None, [], True, 0


class Cluster:
    def __init__(self):
        self.n = [Node() for _ in range(3)]
        self.cut = set()
        self.published = {}                 # height -> block
        self.leaders = {}                   # term -> node
        self.counter = 0

    def reach(self, a, b):
        return self.n[a].up and self.n[b].up and frozenset((a, b)) not in self.cut

    def elect(self, c):
        me = self.n[c]
        if not me.up:
            return False
        me.term += 1
        me.voted = c
        votes = 1
        last = (me.log[-1][0], len(me.log)) if me.log else (0, 0)
        for p in range(3):
            if p == c or not self.reach(c, p):
                continue
            o = self.n[p]
            if me.term > o.term:
                o.term, o.voted, o.leading = me.term, None, 0
            theirs = (o.log[-1][0], len(o.log)) if o.log else (0, 0)
            if me.term == o.term and o.voted in (None, c) and last >= theirs:
                o.voted = c
                votes += 1
        if votes >= 2:
            assert self.leaders.setdefault(me.term, c) == c      # one leader per term
            me.leading = me.term
            return True
        return False

    def make_block(self, c):
        """A node that believes it leads (maybe wrongly) tries to publish the next block."""
        me = self.n[c]
        if not me.up or not me.leading:
            return False
        self.counter += 1
        entry = (me.leading, f"b{self.counter}")
        new_log = me.log + [entry]
        acks = 1
        for p in range(3):
            if p == c or not self.reach(c, p):
                continue
            o = self.n[p]
            if me.leading >= o.term:
                if o.term < me.leading:
                    o.term, o.voted, o.leading = me.leading, None, 0
                o.log = list(new_log)
                acks += 1
        if acks < 2:
            return False                    # nothing goes out
        me.log = new_log
        h = len(me.log)
        assert self.published.setdefault(h, entry) == entry      # never two blocks at one height
        return True


# the scripted story on the cards
c = Cluster()
assert c.elect(0) and c.make_block(0)
c.cut = set([frozenset((0, 1)), frozenset((0, 2))])             # the leader is cut off, still alive
assert c.elect(1) and c.n[1].leading == 2
assert c.n[0].leading == 1                                       # it still thinks it leads
assert c.make_block(0) is False and c.make_block(1) is True
print(f"majority: cut off leader publishes {int(False)}, new leader term {c.n[1].leading}")
c.cut = set()
c.n[1].up = False                                                # then the new leader dies
assert c.elect(2) and c.make_block(2)
c.n[0].up = False                                                # two of three down
assert c.elect(2) is False and c.make_block(2) is False
print("two of three down: no new leader, no blocks")

# random trouble
rng = random.Random(7)
blocks = terms = stale = 0
for trial in range(3000):
    c = Cluster()
    for step in range(120):
        r = rng.random()
        a, b = rng.sample(range(3), 2)
        if r < 0.10:
            c.cut.add(frozenset((a, b)))
        elif r < 0.22:
            c.cut.discard(frozenset((a, b)))
        elif r < 0.27:
            c.n[a].up = False
            c.n[a].leading = 0                                   # a crash forgets it was leader
        elif r < 0.37:
            c.n[a].up = True
        elif r < 0.50:
            c.elect(a)
        else:
            before = c.n[a].leading
            ok = c.make_block(a)
            blocks += ok
            stale += bool(before and not ok and c.n[a].up and any(x.term > before for x in c.n))
    terms += len(c.leaders)
assert blocks > 10_000 and stale > 1000
print(f"random trials 3000 blocks {blocks} leader terms {terms} stale leader attempts refused {stale}")
print("two leaders in one term 0, two blocks at one height 0")

# ---------- 3. the waiting line dies with the leader; the wallet sends again ----------


class Leader:
    def __init__(self):
        self.queue, self.ran = [], []          # the waiting line lives in memory only


def apply(tx, nonce, ran, check=True):
    who, n = tx
    if check and n != nonce[who]:
        return False
    nonce[who] += 1
    ran.append(tx)
    return True


tx, nonce, chain = ("alice", 7), {"alice": 7}, []
print(f"alice nonce {tx[1]}")
old = Leader()
old.queue.append(tx)
del old                                                  # it dies before running the transaction
new = Leader()
assert new.queue == [] and chain == []                   # the line is gone
new.queue.append(tx)                                     # the wallet sends the same signed bytes again
assert apply(new.queue.pop(0), nonce, chain)
assert apply(tx, nonce, chain) is False                  # sent once more: refused
assert chain == [tx]
assert apply(tx, nonce, chain, check=False) and chain.count(tx) == 2      # without the check: twice
print("resent transaction runs once with the nonce check, twice without")

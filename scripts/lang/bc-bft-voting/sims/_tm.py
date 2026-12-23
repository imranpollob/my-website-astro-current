"""Algorithm 1 of Buchman, Kwon and Milosevic, "The latest gossip on BFT consensus"
(arXiv 1807.04938), for one height and four validators with equal voting power.
Line numbers in comments are the paper's. A Byzantine validator runs no code: a scenario
sends its messages by hand, and may send different ones to different validators."""

NAMES = ["V1", "V2", "V3", "V4"]
N, F = 4, 1
QUORUM = 2 * F + 1          # "2f + 1"
NIL = "nil"


def proposer(rnd):
    """CometBFT's weighted round robin (spec/consensus/proposer-selection.md), equal powers."""
    prio = {v: 0 for v in NAMES}
    for _ in range(rnd + 1):
        for v in NAMES:
            prio[v] += 1
        best = max(NAMES, key=lambda v: (prio[v], -NAMES.index(v)))
        prio[best] -= N
    return best


class Node:
    def __init__(self, name, net, own, locking=True):
        self.name, self.net, self.own, self.locking = name, net, own, locking
        self.round, self.step = 0, "propose"
        self.locked, self.locked_round = None, -1
        self.valid, self.valid_round = None, -1
        self.decision, self.decided_round = None, None
        self.proposals, self.prevotes, self.precommits = {}, {}, {}
        self.once, self.timers, self.refused = set(), [], []

    # ----- StartRound, lines 11 to 21 -----
    def start(self, rnd):
        self.round, self.step = rnd, "propose"
        if proposer(rnd) == self.name:
            value = self.valid if self.valid is not None else self.own
            self.net.broadcast(self.name, ("proposal", rnd, value, self.valid_round))
        else:
            self.timers.append(("propose", rnd))
        self.run()

    def receive(self, src, msg):
        if self.decision is not None:
            return
        kind, rnd = msg[0], msg[1]
        if kind == "proposal":
            if src == proposer(rnd):
                self.proposals.setdefault(rnd, (msg[2], msg[3]))
        else:
            box = self.prevotes if kind == "prevote" else self.precommits
            box.setdefault(rnd, {}).setdefault(src, msg[2])     # one vote per sender
        self.run()

    def count(self, box, rnd, value=None):
        votes = box.get(rnd, {})
        return len(votes) if value is None else sum(1 for v in votes.values() if v == value)

    def vote(self, kind, value):
        self.step = kind
        self.net.broadcast(self.name, (kind, self.round, value))

    def first(self, key):
        if key in self.once:
            return False
        self.once.add(key)
        return True

    def run(self):
        moved = True
        while moved and self.decision is None:
            moved = False
            r = self.round
            prop = self.proposals.get(r)
            if self.step == "propose" and prop:
                value, vr = prop
                free = not self.locking or self.locked == value
                if vr == -1:                                                    # line 22
                    ok = free or self.locked_round == -1
                elif 0 <= vr < r and self.count(self.prevotes, vr, value) >= QUORUM:   # line 28
                    ok = free or self.locked_round <= vr
                else:
                    ok = None
                if ok is not None:
                    if not ok:
                        self.refused.append((r, value))
                    self.vote("prevote", value if ok else NIL)
                    moved = True
            if self.step == "prevote" and self.count(self.prevotes, r) >= QUORUM and self.first(("t-prevote", r)):
                self.timers.append(("prevote", r))                              # line 34
                moved = True
            if prop and self.step != "propose" and self.count(self.prevotes, r, prop[0]) >= QUORUM \
                    and self.first(("polka", r)):                               # line 36
                value = prop[0]
                self.valid, self.valid_round = value, r
                if self.step == "prevote":
                    self.locked, self.locked_round = value, r
                    self.vote("precommit", value)
                moved = True
            if self.step == "prevote" and self.count(self.prevotes, r, NIL) >= QUORUM:    # line 44
                self.vote("precommit", NIL)
                moved = True
            if self.count(self.precommits, r) >= QUORUM and self.first(("t-precommit", r)):  # line 47
                self.timers.append(("precommit", r))
                moved = True
            for pr, (value, _) in sorted(self.proposals.items()):              # line 49
                if self.decision is None and self.count(self.precommits, pr, value) >= QUORUM:
                    self.decision, self.decided_round = value, pr
            later = {}
            for box in (self.prevotes, self.precommits):                       # line 55
                for rr, votes in box.items():
                    if rr > self.round:
                        later.setdefault(rr, set()).update(votes)
            skip = [rr for rr, who in later.items() if len(who) >= F + 1]
            if skip and self.decision is None:
                self.start(max(skip))
                return

    def timeout(self, kind, rnd):                                               # lines 57 to 67
        if self.decision is not None or rnd != self.round:
            return
        if kind == "propose" and self.step == "propose":
            self.vote("prevote", NIL)
        elif kind == "prevote" and self.step == "prevote":
            self.vote("precommit", NIL)
        elif kind == "precommit":
            self.start(rnd + 1)
            return
        self.run()


class Net:
    """Messages wait in a pool until a scenario delivers them."""

    def __init__(self, liars=(), locking=True):
        self.pool, self.liars = [], tuple(liars)
        own = {"V1": "A", "V2": "B", "V3": "C", "V4": "D"}
        self.nodes = {v: Node(v, self, own[v], locking) for v in NAMES if v not in liars}

    def broadcast(self, src, msg):
        for dst in NAMES:
            if dst != src and dst in self.nodes:
                self.pool.append((src, dst, msg))
        if src in self.nodes:
            self.nodes[src].receive(src, msg)

    def lie(self, dst, kind, rnd, value, vr=-1, src=None):
        src = src or self.liars[0]
        assert src in self.liars
        msg = (kind, rnd, value, vr) if kind == "proposal" else (kind, rnd, value)
        self.pool.append((src, dst, msg))

    def start(self):
        for v in sorted(self.nodes):
            self.nodes[v].start(0)

    def deliver(self, want=lambda src, dst, msg: True):
        """Deliver every waiting message that matches, including those this creates."""
        while True:
            for i, m in enumerate(self.pool):
                if want(*m):
                    src, dst, msg = self.pool.pop(i)
                    self.nodes[dst].receive(src, msg)
                    break
            else:
                return

    def fire(self, name, kind, rnd):
        assert (kind, rnd) in self.nodes[name].timers, (name, kind, rnd, self.nodes[name].timers)
        self.nodes[name].timeout(kind, rnd)

    def decisions(self):
        return {v: n.decision for v, n in sorted(self.nodes.items())}

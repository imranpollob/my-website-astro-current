"""A toy Raft used by the ds-raft sims: elections and log replication, no snapshots, no membership changes.

Crash faults only. Servers may stop, restart, lose or delay messages, and be cut apart, but they never lie.
currentTerm, votedFor and the log survive a restart. commitIndex and the leader's bookkeeping do not.
"""
import random

FOLLOWER, CANDIDATE, LEADER = "follower", "candidate", "leader"


class Node:
    def __init__(self, i, n, vote_check=True, current_term_only=True, on_leader=None, on_commit=None):
        self.id, self.n = i, n
        self.vote_check, self.current_term_only = vote_check, current_term_only
        self.on_leader, self.on_commit = on_leader, on_commit
        self.term, self.voted, self.log = 0, None, []  # persistent; a log entry is (term, command)
        self.restart()

    def restart(self):
        self.role, self.commit, self.votes = FOLLOWER, 0, set()
        self.next, self.match = {}, {}

    def others(self):
        return [p for p in range(1, self.n + 1) if p != self.id]

    def last(self):
        """(term of the last entry, length): the tuple that says which log is more up to date."""
        return (self.log[-1][0] if self.log else 0, len(self.log))

    def step_to(self, term):
        if term > self.term:
            self.term, self.voted, self.role = term, None, FOLLOWER

    # ---- elections ----
    def start_election(self):
        self.term, self.voted, self.role, self.votes = self.term + 1, self.id, CANDIDATE, {self.id}
        return [(p, ("vote?", self.term, self.id, *self.last())) for p in self.others()]

    def become_leader(self):
        self.role = LEADER
        self.next = {p: len(self.log) + 1 for p in self.others()}
        self.match = {p: 0 for p in self.others()}
        if self.on_leader:
            self.on_leader(self)
        return self.heartbeats()

    # ---- replication ----
    def append_for(self, p):
        prev = self.next[p] - 1
        prev_term = self.log[prev - 1][0] if prev else 0
        return (p, ("append", self.term, self.id, prev, prev_term, tuple(self.log[prev:]), self.commit))

    def heartbeats(self):
        return [self.append_for(p) for p in self.others()]

    def submit(self, command):
        assert self.role == LEADER
        self.log.append((self.term, command))
        return self.heartbeats()

    def advance_commit(self):
        for index in range(len(self.log), self.commit, -1):
            copies = 1 + sum(1 for p in self.others() if self.match[p] >= index)
            own_term = self.log[index - 1][0] == self.term
            if copies * 2 > self.n and (own_term or not self.current_term_only):
                old, self.commit = self.commit, index
                if self.on_commit:
                    self.on_commit(self, old)
                return

    # ---- one message in, a list of (to, message) out, plus "reset my election timer" ----
    def receive(self, msg):
        kind, term = msg[0], msg[1]
        self.step_to(term)
        if kind == "vote?":
            _, _, cand, last_term, last_len = msg
            fresh = not self.vote_check or (last_term, last_len) >= self.last()
            ok = term == self.term and self.voted in (None, cand) and fresh
            if ok:
                self.voted = cand
            return [(cand, ("vote", self.term, self.id, ok))], ok
        if kind == "vote":
            _, _, voter, ok = msg
            if ok and self.role == CANDIDATE and term == self.term:
                self.votes.add(voter)
                if len(self.votes) * 2 > self.n:
                    return self.become_leader(), True
            return [], False
        if kind == "append":
            _, _, leader, prev, prev_term, entries, leader_commit = msg
            if term < self.term:
                return [(leader, ("appended", self.term, self.id, False, 0))], False
            self.role = FOLLOWER
            if prev and (len(self.log) < prev or self.log[prev - 1][0] != prev_term):
                return [(leader, ("appended", self.term, self.id, False, 0))], True
            for k, entry in enumerate(entries):
                at = prev + k
                if at < len(self.log) and self.log[at][0] != entry[0]:
                    del self.log[at:]
                if at >= len(self.log):
                    self.log.append(entry)
            match = prev + len(entries)
            if leader_commit > self.commit:
                self.commit = max(self.commit, min(leader_commit, match))
            return [(leader, ("appended", self.term, self.id, True, match))], True
        _, _, follower, ok, match = msg
        if self.role != LEADER or term != self.term:
            return [], False
        if ok:
            self.match[follower] = max(self.match[follower], match)
            self.next[follower] = self.match[follower] + 1
            self.advance_commit()
            return [], False
        self.next[follower] = max(1, self.next[follower] - 1)
        return [self.append_for(follower)], False


class Run:
    """A seeded run of N servers: random delay, loss, crashes, restarts and cuts, with safety checks."""

    def __init__(self, seed, n=5, ticks=1500, vote_check=True, drop=0.08, down_from_start=()):
        self.rng = random.Random(seed)
        self.n, self.ticks, self.drop = n, ticks, drop
        self.nodes = {i: Node(i, n, vote_check, True, self.saw_leader, self.saw_commit) for i in range(1, n + 1)}
        self.down = set(down_from_start)
        self.fixed_down = set(down_from_start)
        self.side = {i: 0 for i in self.nodes}
        self.wire = {}  # tick -> list of (src, dst, message)
        self.deadline = {i: self.wait() for i in self.nodes}
        self.leaders = {}      # term -> server
        self.committed = {}    # index -> (entry, term of the leader that committed it)
        self.broken = {"two leaders in a term": 0, "committed entry changed": 0,
                       "new leader missing a committed entry": 0, "logs that do not match": 0}
        self.now = 0

    def wait(self):
        return self.rng.randint(30, 60)

    def saw_leader(self, node):
        if self.leaders.setdefault(node.term, node.id) != node.id:
            self.broken["two leaders in a term"] += 1
        for index, (entry, at_term) in self.committed.items():
            if at_term < node.term and (len(node.log) < index or node.log[index - 1] != entry):
                self.broken["new leader missing a committed entry"] += 1
                break

    def saw_commit(self, node, old):
        for index in range(old + 1, node.commit + 1):
            entry = node.log[index - 1]
            if index not in self.committed:
                self.committed[index] = (entry, node.term)
            elif self.committed[index][0] != entry:
                self.broken["committed entry changed"] += 1

    def send(self, src, out):
        for dst, msg in out:
            if self.rng.random() >= self.drop:
                self.wire.setdefault(self.now + self.rng.randint(1, 5), []).append((src, dst, msg))

    def check_logs(self):
        logs = [self.nodes[i].log for i in self.nodes]
        for a in logs:
            for b in logs:
                for k in range(min(len(a), len(b)), 0, -1):
                    if a[k - 1][0] == b[k - 1][0]:
                        if a[:k] != b[:k]:
                            self.broken["logs that do not match"] += 1
                        break
        for node in self.nodes.values():
            for index in range(1, min(node.commit, len(node.log)) + 1):
                if index in self.committed and self.committed[index][0] != node.log[index - 1]:
                    self.broken["committed entry changed"] += 1
                    return

    def chaos(self):
        r = self.rng.random()
        up = [i for i in self.nodes if i not in self.down]
        if r < 0.006 and len(up) > 1:
            leaders = [i for i in up if self.nodes[i].role == LEADER]
            victim = self.rng.choice(leaders if leaders and self.rng.random() < 0.6 else up)
            self.down.add(victim)
        elif r < 0.020 and self.down - self.fixed_down:
            back = self.rng.choice(sorted(self.down - self.fixed_down))
            self.down.remove(back)
            self.nodes[back].restart()
            self.deadline[back] = self.now + self.wait()
        elif r < 0.024:
            cut = self.rng.sample(sorted(self.nodes), 2)
            self.side = {i: int(i in cut) for i in self.nodes}
        elif r < 0.036:
            self.side = {i: 0 for i in self.nodes}

    def step(self, chaos=True):
        self.now += 1
        if chaos:
            self.chaos()
        for src, dst, msg in self.wire.pop(self.now, []):
            if dst in self.down or self.side[src] != self.side[dst]:
                continue
            out, reset = self.nodes[dst].receive(msg)
            if reset:
                self.deadline[dst] = self.now + self.wait()
            self.send(dst, out)
        for i, node in self.nodes.items():
            if i in self.down:
                continue
            if node.role == LEADER:
                if self.now % 8 == 0:
                    self.send(i, node.heartbeats())
                if self.rng.random() < 0.04:
                    self.send(i, node.submit(f"block {self.now}"))
            elif self.now >= self.deadline[i]:
                self.send(i, node.start_election())
                self.deadline[i] = self.now + self.wait()
        if self.now % 25 == 0:
            self.check_logs()

    def go(self, chaos=True):
        for _ in range(self.ticks):
            self.step(chaos)
        self.check_logs()
        return self

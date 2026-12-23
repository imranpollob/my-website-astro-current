"""A toy lock manager. Every step is chosen by the caller, so a run is fully repeatable.

A transaction is a list of steps:
  ("lock", row, mode)         mode "X" (write) or "S" (shared read)
  ("lockall", rows)           every row for writing at once, or none
  ("add", row, amount)        change a balance (needs the write lock)
then it commits and releases everything. A transaction that must wait does not move.
The waits-for graph has an arrow from each waiter to each holder that blocks it.
If the arrows make a loop, the victim is cancelled: its changes are undone, its locks
are released, and it starts again from its first step.
"""


class Sim:
    def __init__(self, balances, programs, victim=None):
        self.bal = dict(balances)
        self.prog = dict(programs)                  # name -> list of steps
        self.pc = {n: 0 for n in self.prog}
        self.done = []                              # commit order
        self.locks = {}                             # row -> {name: mode}
        self.wait = {}                              # name -> step it waits on
        self.undo = {n: [] for n in self.prog}
        self.victim = victim or (lambda cycle, closer: closer)
        self.log = []
        self.cycles = []                            # every loop found
        self.waits = 0

    def blockers(self, name, step):
        """Who holds a lock that stops this step."""
        if step[0] == "lock":
            rows, mode = [step[1]], step[2]
        else:
            rows, mode = step[1], "X"
        return sorted({o for r in rows for o, m in self.locks.get(r, {}).items()
                       if o != name and "X" in (mode, m)})

    def ready(self):
        """Transactions that can take their next step now."""
        out = []
        for n in self.prog:
            if n in self.done:
                continue
            if n in self.wait and self.blockers(n, self.wait[n]):
                continue
            out.append(n)
        return out

    def find_cycle(self, start):
        """A loop in the waits-for graph that comes back to start, or None."""
        seen = set()

        def walk(n, path):
            if n not in self.wait:
                return None
            for o in self.blockers(n, self.wait[n]):
                if o == start:
                    return path
                if o not in seen:
                    seen.add(o)
                    found = walk(o, path + [o])
                    if found:
                        return found
            return None

        return walk(start, [start])

    def step(self, n):
        assert n not in self.done
        if self.pc[n] == len(self.prog[n]):
            self.release(n)
            self.done.append(n)
            self.log.append((n, "commit"))
            return
        s = self.prog[n][self.pc[n]]
        if s[0] == "add":
            row, amount = s[1], s[2]
            assert self.locks[row][n] == "X", "writes need the write lock"
            self.bal[row] += amount
            self.undo[n].append((row, amount))
            self.log.append((n, "add", row, amount))
            self.pc[n] += 1
            return
        if self.blockers(n, s):
            assert n not in self.wait
            self.wait[n] = s
            self.waits += 1
            self.log.append((n, "waits", s[1], tuple(self.blockers(n, s))))
            cycle = self.find_cycle(n)
            if cycle:
                self.cycles.append(cycle)
                self.abort(self.victim(cycle, n))
            return
        self.wait.pop(n, None)
        rows, mode = ([s[1]], s[2]) if s[0] == "lock" else (s[1], "X")
        for r in rows:
            self.locks.setdefault(r, {})[n] = mode
        self.log.append((n, "locks", s[1], mode))
        self.pc[n] += 1

    def release(self, n):
        for holders in self.locks.values():
            holders.pop(n, None)

    def abort(self, n):
        for row, amount in reversed(self.undo[n]):
            self.bal[row] -= amount
        self.undo[n] = []
        self.release(n)
        self.wait.pop(n, None)
        self.pc[n] = 0
        self.log.append((n, "aborted"))

    def run(self, rng):
        """Random order of steps until every transaction has committed."""
        steps = 0
        while len(self.done) < len(self.prog):
            ready = self.ready()
            assert ready, "stuck: every live transaction is waiting and no loop was found"
            self.step(rng.choice(ready))
            steps += 1
            assert steps < 10000
        return self


def transfer(src, dst, amount, how="source"):
    """The steps of one transfer. how: source (lock the source first), ordered
    (lock the lower account id first), reverse (higher first), all (both at once)."""
    take, give = ("add", src, -amount), ("add", dst, amount)
    if how == "source":
        return [("lock", src, "X"), take, ("lock", dst, "X"), give]
    if how == "all":
        return [("lockall", (src, dst)), take, give]
    first, second = sorted((src, dst), reverse=(how == "reverse"))
    part = {src: take, dst: give}
    return [("lock", first, "X"), part[first], ("lock", second, "X"), part[second]]


def every_order(make):
    """Run every possible order of steps. make() returns a fresh Sim. Yields finished Sims."""
    def go(prefix):
        s = make()
        for n in prefix:
            s.step(n)
        if len(s.done) == len(s.prog):
            yield s
            return
        ready = s.ready()
        assert ready
        # A cancelled transaction restarts from step one, so cap the depth of retries.
        if len(prefix) > 40:
            return
        for n in ready:
            if s.cycles and n != ready[0]:
                continue                  # one order is enough once a loop was broken
            yield from go(prefix + [n])
    yield from go([])

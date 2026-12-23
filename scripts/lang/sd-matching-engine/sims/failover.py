"""A standby with a term number, and why the engine must not read the clock."""
from _engine import Engine
import _facts as f


class OutputLog:
    def __init__(self):
        self.term, self.kept = 1, []

    def write(self, term, event):
        if term < self.term:
            return False
        self.term = term
        self.kept.append(event)
        return True


orders = [("new",) + o for o in f.RESTING_ORDERS] + [("new",) + f.ALICE]
live, standby = Engine(), Engine()
for m in orders:
    live.apply(m)
    standby.apply(m)
assert live.book.dump() == standby.book.dump()
out = OutputLog()
assert out.write(1, "from the first engine")
assert out.write(2, "from the standby, now leader")
assert not out.write(1, "from the woken old engine")
print("standby book equals live book: yes")
print("term 1 write after term 2: refused")


def run(arrivals, clock):
    """A wrong engine: it drops resting orders older than 60 seconds by reading a clock."""
    eng, born = Engine(), {}
    for i, m in enumerate(arrivals):
        now = clock(i)
        for oid in [o for o, t in born.items() if now - t > 60 and o in eng.book.where]:
            eng.book.remove(oid)
        born[m[1]] = now
        eng.apply(m)
    return eng.book.dump()


msgs = [("new", 1, "sell", 101, 2, "Bob"), ("new", 2, "buy", 101, 2, "Alice")]
live_book = run(msgs, lambda i: [0, 30][i])        # Alice arrived 30 seconds later: they trade
replayed = run(msgs, lambda i: [0, 90][i])         # a clock that says 90 seconds: Bob has "expired"
assert live_book == () and replayed != live_book
print("engine that reads a clock: replay gives a different book")

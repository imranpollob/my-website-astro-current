"""The animated scenario: six orders wait, then Alice buys eight at up to 102."""
import _facts as f
from _engine import Engine

eng = Engine()
for o in f.RESTING_ORDERS:
    eng.apply(("new",) + o)
assert (eng.book.best("buy"), eng.book.best("sell")) == (100, 101)
print(f"before: best bid {eng.book.best('buy')} best ask {eng.book.best('sell')}")



class Money:
    """A toy ledger hold: money that is held cannot back another order."""

    def __init__(self, balance):
        self.balance, self.held = balance, 0

    def hold(self, amount):
        if amount > self.balance - self.held:
            return False
        self.held += amount
        return True


oid, side, limit, qty, owner = f.ALICE
hold = limit * qty
alice = Money(hold)                       # just enough for this order
assert alice.hold(hold)
assert not alice.hold(hold)               # "the same money cannot back two orders"
out = eng.apply(("new",) + f.ALICE)
trades = [e for _, e in out if e[0] == "trade"]
# price first (101 before 102), then arrival order (number 2 before number 3); number 1 came first but asks more
assert [(t[1], t[2], t[4]) for t in trades] == [(101, 2, 2), (101, 1, 3), (102, 3, 1)]
rest = [e for _, e in out if e[0] == "rest"]
assert rest == [("rest", 7, "buy", 102, 2, "Alice")]
paid = sum(t[1] * t[2] for t in trades)
still = rest[0][3] * rest[0][4]
freed = hold - paid - still
assert (hold, paid, still, freed) == (816, 609, 204, 3)
assert (eng.book.best("buy"), eng.book.best("sell")) == (102, 103)
for t in trades:
    print(f"trade with number {t[4]}: {t[2]} at {t[1]}")
print(f"rests {rest[0][4]} at {rest[0][3]}")
print(f"after: best bid {eng.book.best('buy')} best ask {eng.book.best('sell')}")
print(f"hold {hold} paid {paid} still held {still} freed {freed}")
print(f"events {out[0][0]} to {out[-1][0]}")
print("second order on the same money: refused")
got = [n for n, _ in out]
lost = got[2]
seen = [n for n in got if n != lost]
jump = next(b for a, b in zip(seen, seen[1:]) if b != a + 1)
assert (lost, jump) == (9, 10)
print(f"a follower that misses event {lost} sees {jump} too early")

"""Random orders, cancels and changes: check the rules after every step, then replay."""
import random

from _engine import Book, Engine, crosses, follow


class Naive:
    """A second, slow matcher that just sorts every order by price then arrival."""

    def __init__(self):
        self.orders = {}      # id -> [arrival, side, price, qty]
        self.tick = 0

    def add(self, oid, side, price, qty):
        trades = []
        while qty:
            sign = 1 if side == "buy" else -1
            best = sorted((o[2] * sign, o[0], i) for i, o in self.orders.items()
                          if o[1] != side and crosses(side, price, o[2]))
            if not best:
                break
            maker = best[0][2]
            n = min(qty, self.orders[maker][3])
            trades.append(("trade", self.orders[maker][2], n, oid, maker))
            qty -= n
            self.orders[maker][3] -= n
            if not self.orders[maker][3]:
                del self.orders[maker]
        if qty:
            self.tick += 1
            self.orders[oid] = [self.tick, side, price, qty]
        return trades

    def apply(self, m):
        if m[0] == "new":
            return self.add(m[1], m[2], m[3], m[4])
        if m[1] not in self.orders:
            return []
        if m[0] == "cancel":
            del self.orders[m[1]]
            return []
        _, side, price, qty = self.orders[m[1]]
        if m[2] == price and m[3] <= qty:
            self.orders[m[1]][3] = m[3]
            return []
        del self.orders[m[1]]
        return self.add(m[1], side, m[2], m[3])


rng = random.Random(7)
eng, naive, log, live_ids = Engine(), Naive(), [], []
trades = 0
for seq in range(1, 4001):
    r = rng.random()
    if r < 0.7 or not live_ids:
        msg = ("new", seq, rng.choice(["buy", "sell"]), rng.randint(96, 104), rng.randint(1, 9), "someone")
        live_ids.append(seq)
    elif r < 0.85:
        msg = ("cancel", rng.choice(live_ids))
    else:
        msg = ("change", rng.choice(live_ids), rng.randint(96, 104), rng.randint(1, 9))
    log.append((seq, msg))
    out = eng.apply(msg)
    got = [e for _, e in out if e[0] == "trade"]
    assert got == naive.apply(msg), seq                        # price-time priority on every fill
    trades += len(got)
    bid, ask = eng.book.best("buy"), eng.book.best("sell")
    assert bid is None or ask is None or bid < ask, seq        # never a crossed book

replay = Engine()
for _, m in log:
    replay.apply(m)
assert replay.book.dump() == eng.book.dump() and replay.events == eng.events

assert follow(Book(), eng.events).dump() == eng.book.dump()

half = Engine()
for _, m in log[:2000]:
    half.apply(m)
snapshot = half.book.dump()
restored = Engine()
for side, p, q in snapshot:
    for oid, qty, owner in q:
        restored.book.rest(oid, side, p, qty, owner)
for _, m in log[2000:]:
    restored.apply(m)
assert restored.book.dump() == eng.book.dump()

# a follower that misses one event sees the number jump
numbers = [n for n, _ in eng.events]
lost = numbers[:100] + numbers[101:]
gaps = [b for a, b in zip(lost, lost[1:]) if b != a + 1]
assert gaps == [102]

print(f"messages {len(log)} trades {trades} events {len(eng.events)}")
print("price-time priority on every fill: yes")
print("crossed book after any step: never")
print("replay of the input log: same book, same events")
print("events alone rebuild the book: yes")
print("snapshot plus the rest of the log: same book")

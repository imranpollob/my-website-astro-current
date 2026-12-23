"""A toy price-time matching engine for one market. Integer prices and sizes.

Input messages (a sequencer numbers them):
  ("new", order_id, side, price, qty, owner)   side is "buy" or "sell"
  ("cancel", order_id)
  ("change", order_id, price, qty)
The engine reads no clock, draws no random number and calls nothing outside itself.
Output events are numbered one by one:
  ("trade", price, qty, taker_id, maker_id)   price is always the resting order's price
  ("rest", order_id, side, price, qty, owner)
  ("remove", order_id)
  ("shrink", order_id, qty)
"""
from bisect import bisect_left, insort
from collections import deque


class Book:
    def __init__(self):
        self.level = {"buy": {}, "sell": {}}     # price -> deque of [order_id, qty, owner], oldest first
        self.prices = {"buy": [], "sell": []}    # sorted prices that have orders
        self.where = {}                          # order_id -> (side, price), so a cancel is quick

    def best(self, side):
        p = self.prices[side]
        if not p:
            return None
        return p[-1] if side == "buy" else p[0]

    def rest(self, oid, side, price, qty, owner):
        if price not in self.level[side]:
            self.level[side][price] = deque()
            insort(self.prices[side], price)
        self.level[side][price].append([oid, qty, owner])
        self.where[oid] = (side, price)

    def entry(self, oid):
        side, price = self.where[oid]
        return next(e for e in self.level[side][price] if e[0] == oid)

    def remove(self, oid):
        side, price = self.where.pop(oid)
        q = self.level[side][price]
        q.remove(next(e for e in q if e[0] == oid))
        if not q:
            del self.level[side][price]
            del self.prices[side][bisect_left(self.prices[side], price)]

    def shrink(self, oid, qty):
        self.entry(oid)[1] = qty

    def dump(self):
        return tuple((side, p, tuple(tuple(e) for e in self.level[side][p]))
                     for side in ("buy", "sell") for p in self.prices[side])


def crosses(side, price, other):
    return other is not None and (price >= other if side == "buy" else price <= other)


class Engine:
    def __init__(self):
        self.book = Book()
        self.events = []      # (event number, event)

    def emit(self, ev):
        self.events.append((len(self.events) + 1, ev))

    def match(self, oid, side, price, qty, owner):
        other = "sell" if side == "buy" else "buy"
        b = self.book
        while qty and crosses(side, price, b.best(other)):
            p = b.best(other)
            maker = b.level[other][p][0]           # the oldest order at the best price
            n = min(qty, maker[1])
            self.emit(("trade", p, n, oid, maker[0]))
            qty -= n
            if n == maker[1]:
                b.remove(maker[0])
            else:
                maker[1] -= n
        if qty:
            b.rest(oid, side, price, qty, owner)
            self.emit(("rest", oid, side, price, qty, owner))

    def apply(self, msg):
        start = len(self.events)
        if msg[0] == "new":
            _, oid, side, price, qty, owner = msg
            self.match(oid, side, price, qty, owner)
        elif msg[0] == "cancel":
            if msg[1] in self.book.where:
                self.book.remove(msg[1])
                self.emit(("remove", msg[1]))
        else:
            _, oid, price, qty = msg
            if oid in self.book.where:
                side, old_price = self.book.where[oid]
                e = self.book.entry(oid)
                if price == old_price and qty <= e[1]:       # smaller: keeps its place
                    self.book.shrink(oid, qty)
                    self.emit(("shrink", oid, qty))
                else:                                        # bigger or new price: back of the line
                    owner = e[2]
                    self.book.remove(oid)
                    self.emit(("remove", oid))
                    self.match(oid, side, price, qty, owner)
        return self.events[start:]


def follow(book, events):
    """Rebuild a book from output events only, as a market data follower would."""
    for _, ev in events:
        if ev[0] == "rest":
            book.rest(*ev[1:])
        elif ev[0] == "remove":
            book.remove(ev[1])
        elif ev[0] == "shrink":
            book.shrink(ev[1], ev[2])
        else:
            _, _, n, _, maker = ev
            left = book.entry(maker)[1] - n
            if left:
                book.shrink(maker, left)
            else:
                book.remove(maker)
    return book

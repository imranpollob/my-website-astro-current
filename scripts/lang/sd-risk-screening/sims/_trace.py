"""A toy tracer. Money is counted with the "haircut" rule: a payment carries the same share of
tainted money as the wallet it leaves. Each tainted part remembers how many payments (hops) it is
from a listed address. Exact fractions, so two ways of counting can be compared for equality."""
from fractions import Fraction as F

DEEP = 50  # further than any chain in these toys


class Book:
    def __init__(self, listed=(), services=()):
        self.listed, self.services = set(listed), set(services)
        self.bal, self.dirty, self.log = {}, {}, []

    def fund(self, who, amount):
        """Clean money from outside the toy."""
        self.bal[who] = self.bal.get(who, F(0)) + F(amount)
        self.log.append((None, who, F(amount)))

    def pay(self, a, b, amount):
        v = F(amount)
        assert 0 < v <= self.bal[a], (a, b, amount)
        if a in self.listed:
            moved = {1: v}
        elif a in self.services:
            moved = {}  # money pooled by a known service: the trail stops
        else:
            frac = v / self.bal[a]
            moved = {}
            for h, d in list(self.dirty.get(a, {}).items()):
                moved[h + 1] = d * frac
                self.dirty[a][h] = d - d * frac
        self.bal[a] -= v
        self.bal[b] = self.bal.get(b, F(0)) + v
        for h, d in moved.items():
            if h <= DEEP:
                self.dirty.setdefault(b, {})
                self.dirty[b][h] = self.dirty[b].get(h, F(0)) + d
        self.log.append((a, b, v))

    def tainted(self, who, hops=DEEP):
        return sum((d for h, d in self.dirty.get(who, {}).items() if h <= hops), F(0))

    def share(self, who, hops=DEEP):
        if who in self.listed:
            return F(1)
        return self.tainted(who, hops) / self.bal[who] if self.bal.get(who) else F(0)

    def nearest(self, who):
        near = [h for h, d in self.dirty.get(who, {}).items() if d > 0]
        return min(near) if near else None


def walk_back(book, who, upto, hops, seen):
    """The same share, found by reading history backwards. seen counts the wallets looked up."""
    seen.append(who)
    bal = dirty = F(0)
    for i, (a, b, v) in enumerate(book.log[:upto]):
        if b == who:
            bal += v
            if a in book.listed:
                dirty += v if hops >= 1 else 0
            elif a is not None and a not in book.services and hops >= 1:
                dirty += v * walk_back(book, a, i, hops - 1, seen)
        elif a == who:
            dirty -= dirty * v / bal
            bal -= v
    return dirty / bal if bal else F(0)


# The rule at the gate. The two limits are made up for the example.
SHARE_LIMIT, AMOUNT_LIMIT = F(1, 10), F(5)


def decide(book, sender, amount, to=None, hops=DEEP):
    if sender in book.listed or to in book.listed:
        return "block"
    share = book.share(sender, hops)
    if share >= SHARE_LIMIT or share * F(amount) >= AMOUNT_LIMIT:
        return "review"
    return "allow"

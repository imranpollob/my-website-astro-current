"""Toy model of a database that writes a log first and pages later.

Disk: pages (balances plus the log position each page holds), the flushed part of the log, and a
checkpoint mark. Memory: the pages being changed and the log records not yet flushed. A crash
throws memory away. A toy: real engines are far more careful than this.
"""
import random

PER_PAGE = 10


class Store:
    def __init__(self, accounts, start=100):
        self.n = accounts
        self.pages = {}                      # disk: page -> (lsn, dict of balances)
        for a in range(accounts):
            self.pages.setdefault(a // PER_PAGE, (0, {}))[1][a] = start
        self.log = []                        # disk: flushed records (lsn, ((account, new balance), ...))
        self.redo = 0                        # disk: replay starts after this log position
        self.boot()

    def boot(self):
        self.mem = dict()                    # memory: page -> [lsn, balances, dirty]
        self.tail = []                       # memory: records not yet flushed
        self.lsn = self.log[-1][0] if self.log else 0
        self.page_writes = 0

    def page(self, p):
        if p not in self.mem:
            lsn, bal = self.pages[p]
            self.mem[p] = [lsn, dict(bal), False]
        return self.mem[p]

    def balance(self, a):
        return self.page(a // PER_PAGE)[1][a]

    def transfer(self, a, b, amount):
        """Both new balances go in one record, then into the pages in memory."""
        self.lsn += 1
        new = ((a, self.balance(a) - amount), (b, self.balance(b) + amount))
        self.tail.append((self.lsn, new))
        self.apply(self.lsn, new)

    def apply(self, lsn, new):
        touched = sorted({a // PER_PAGE for a, _ in new})
        behind = [p for p in touched if self.page(p)[0] < lsn]
        for a, v in new:
            if a // PER_PAGE in behind:
                self.page(a // PER_PAGE)[1][a] = v
        for p in behind:
            pg = self.page(p)
            pg[0], pg[2] = lsn, True

    def flush(self):
        """The log reaches the disk (what fsync buys)."""
        self.log += self.tail
        self.tail = []

    def write_page(self, p):
        lsn, bal, dirty = self.mem[p]
        if not dirty:
            return
        if lsn > (self.log[-1][0] if self.log else 0):
            self.flush()                     # log first: never a page ahead of its record
        self.pages[p] = (lsn, dict(bal))
        self.mem[p][2] = False
        self.page_writes += 1

    def dirty(self):
        return sorted(p for p, v in self.mem.items() if v[2])

    def checkpoint(self, stop_after=None):
        """Write every changed page, then move the mark. stop_after crashes it part way."""
        self.flush()
        mark = self.lsn
        for i, p in enumerate(self.dirty()):
            if stop_after is not None and i == stop_after:
                return False
            self.write_page(p)
        self.redo = mark
        return True

    def recover(self, stop_after=None):
        """Replay the flushed log from the mark. Returns how many records were replayed."""
        self.boot()
        todo = [r for r in self.log if r[0] > self.redo]
        for i, (lsn, new) in enumerate(todo):
            if stop_after is not None and i == stop_after:
                return None
            self.apply(lsn, new)
            if i % 3 == 0:                   # recovery writes some pages as it goes
                for p in self.dirty()[:1]:
                    self.write_page(p)
        return len(todo)

    def state(self):
        return {a: self.balance(a) for a in range(self.n)}


def replayed_from_start(accounts, records, start=100):
    bal = {a: start for a in range(accounts)}
    for _, new in records:
        for a, v in new:
            bal[a] = v
    return bal


def random_transfer(rng, store):
    hot = rng.random() < 0.5
    a = rng.randrange(20) if hot else rng.randrange(store.n)
    b = rng.randrange(store.n)
    while b == a:
        b = rng.randrange(store.n)
    store.transfer(a, b, rng.randint(1, 9))

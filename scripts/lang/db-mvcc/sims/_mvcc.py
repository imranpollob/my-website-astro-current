"""A toy multiversion store: transaction numbers, snapshots, versions and a cleaner.

A toy, not any real engine. A version is stamped with the transaction that made it and,
later, with the one that replaced it. A snapshot is the set of transactions that had
committed when it was taken. The cleaner removes a version only when the transaction that
replaced it is committed in every open snapshot.
"""


class Version:
    def __init__(self, row, value, made, slot):
        self.row, self.value, self.made, self.slot = row, value, made, slot
        self.replaced = None


class Store:
    def __init__(self):
        self.rows = {}          # row -> versions, oldest first
        self.committed = set()
        self.last_xid = 0
        self.slots = 0          # size of the table file, in version slots
        self.free = []          # slots the cleaner has marked for reuse

    def begin(self):
        self.last_xid += 1
        return self.last_xid

    def commit(self, xid):
        self.committed.add(xid)

    def snapshot(self):
        return frozenset(self.committed)

    def _slot(self):
        if self.free:
            return self.free.pop()
        self.slots += 1
        return self.slots - 1

    def insert(self, xid, row, value):
        self.rows.setdefault(row, []).append(Version(row, value, xid, self._slot()))

    def writer_blocked(self, xid, row):
        """True if another, uncommitted transaction already replaced the newest version."""
        v = self.rows[row][-1]
        return v.made != xid and v.made not in self.committed

    def update(self, xid, row, value):
        assert not self.writer_blocked(xid, row), "writers must take turns on one row"
        old = self.rows[row][-1]
        old.replaced = xid
        self.insert(xid, row, value)

    def latest(self, row, xid):
        """The value a writer sees: its own change, or the newest committed one."""
        v = self.rows[row][-1]
        assert v.made == xid or v.made in self.committed
        return v.value

    def visible(self, v, snap):
        return v.made in snap and (v.replaced is None or v.replaced not in snap)

    def read(self, row, snap):
        seen = [v for v in self.rows[row] if self.visible(v, snap)]
        assert len(seen) == 1, (row, len(seen))
        return seen[0].value

    def dead(self):
        """Versions replaced by a committed transaction and not yet removed."""
        return sum(1 for vs in self.rows.values() for v in vs if v.replaced in self.committed)

    def clean(self, open_snapshots=()):
        removed = 0
        for row, vs in self.rows.items():
            keep = []
            for v in vs:
                gone = v.replaced in self.committed and all(v.replaced in s for s in open_snapshots)
                if gone:
                    self.free.append(v.slot)
                    removed += 1
                else:
                    keep.append(v)
            self.rows[row] = keep
        return removed


def setup(balances):
    """A store whose rows were all written by one committed transaction."""
    s = Store()
    s.last_xid = 6      # so the first one is transaction 7, as on the cards
    xid = s.begin()
    for row, value in balances.items():
        s.insert(xid, row, value)
    s.commit(xid)
    return s

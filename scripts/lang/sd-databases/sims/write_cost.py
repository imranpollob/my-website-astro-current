"""What one insert costs with 0, 1 and 3 indexes, in a toy table. A table write and each index entry count as one write."""
from bisect import insort


class Table:
    def __init__(self, indexed):
        self.rows = []
        self.indexes = {col: [] for col in indexed}
        self.writes = 0

    def insert(self, row):
        self.rows.append(row)
        self.writes += 1                      # the table itself
        for col, idx in self.indexes.items():
            insort(idx, (row[col], len(self.rows) - 1))
            self.writes += 1                  # one more entry, in order, in this index


COLS = ["id", "user", "time"]
for n_idx in (0, 1, 3):
    t = Table(COLS[:n_idx])
    for i in range(1000):
        t.insert(dict(id=i, user=i % 37, time=10_000 - i))
    per = t.writes // 1000
    assert t.writes == 1000 * (1 + n_idx)
    # an indexed column is findable without a scan; the others still need one
    print(f"indexes {n_idx} writes per insert {per} for 1000 inserts {t.writes}")
    for col in COLS:
        findable = col in t.indexes
        print(f"  column {col} {'index' if findable else 'scan'}")

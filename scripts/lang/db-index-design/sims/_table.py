"""A toy transfers table and toy indexes as sorted lists.

A toy model. A heap of 10,000 rows, 40 rows to a table page (the same toy table
shape as part one of the playlist). An index is a sorted list of (key, row
position) entries. A query can jump only to a run of entries that share the
values of the index's leading columns; anything else reads the list entry by
entry. No engine is measured here.
"""
import random
from bisect import bisect_left

ROWS, PER_PAGE, SEED = 10_000, 40, 7
ALICE, USERS = "a11c", 2000      # Alice's toy address, and how many others there are
RECEIVED, SENT = 20, 8             # set by hand
FLAGGED = 10                       # rows with the yes/no flag set to yes, set by hand


def table():
    """Rows in insert order. 'from' and 'to' are addresses; blocks only go up."""
    rng = random.Random(SEED)
    users = ["%04x" % n for n in rng.sample(range(0x10000), USERS)]
    assert ALICE not in users
    rows, block = [], 0
    while len(rows) < ROWS:
        block += 1
        for _ in range(min(rng.randint(5, 35), ROWS - len(rows))):
            rows.append({"block": block, "from": rng.choice(users),
                         "to": rng.choice(users), "amount": rng.randint(1, 900),
                         "flagged": False})
    picked = rng.sample(range(ROWS), RECEIVED + SENT)
    for i in picked[:RECEIVED]:
        rows[i]["to"] = ALICE
    for i in picked[RECEIVED:]:
        rows[i]["from"] = ALICE
    for i in rng.sample(range(ROWS), FLAGGED):
        rows[i]["flagged"] = True
    return rows


def page_of(i):
    return i // PER_PAGE + 1


PAGES = page_of(ROWS - 1)


class Index:
    def __init__(self, rows, cols, extra=()):
        self.rows, self.cols, self.extra = rows, tuple(cols), tuple(extra)
        self.entries = sorted((tuple(r[c] for c in cols), i) for i, r in enumerate(rows))

    def covers(self, names):
        return set(names) <= set(self.cols) | set(self.extra)

    def query(self, where, select, limit=None):
        """WHERE column = value for each pair in where, ORDER BY block DESC.

        Returns the matching rows and what was touched: index entries read, table
        rows fetched, the table pages those rows are on, and whether a sort was
        needed.
        """
        prefix = []
        for c in self.cols:
            if c not in where:
                break
            prefix.append(where[c])
        lo, hi = 0, len(self.entries)
        if prefix:
            k = len(prefix)
            lo = bisect_left(self.entries, tuple(prefix), key=lambda e: e[0][:k])
            hi = lo
            while hi < len(self.entries) and self.entries[hi][0][:k] == tuple(prefix):
                hi += 1
        # The run comes out newest first only if block is the next sort column.
        ordered = len(self.cols) > len(prefix) and self.cols[len(prefix)] == "block"
        needed = set(where) | set(select) | {"block"}
        read, fetched, hits = 0, [], []
        for key, i in reversed(self.entries[lo:hi]):      # read backward: newest first
            read += 1
            r = self.rows[i]
            # A condition on a column held in the index is checked before any fetch.
            held = self.cols + self.extra
            if any(c in held and r[c] != v for c, v in where.items()):
                continue
            if not self.covers(needed):
                fetched.append(i)
                if any(r[c] != v for c, v in where.items()):
                    continue
            hits.append(i)
            if limit and ordered and len(hits) == limit:
                break
        if not ordered:
            hits.sort(key=lambda i: -self.rows[i]["block"])
            hits = hits[:limit] if limit else hits
        return {"hits": hits, "entries": read, "rows": len(fetched),
                "fetched": fetched, "pages": len({page_of(i) for i in fetched}),
                "sort": not ordered}


def scan(rows, where, limit=None):
    """No index: read every row, then sort what matched."""
    hits = [i for i, r in enumerate(rows) if all(r[c] == v for c, v in where.items())]
    hits.sort(key=lambda i: -rows[i]["block"])
    return {"hits": hits[:limit] if limit else hits, "entries": 0, "rows": len(rows),
            "pages": page_of(len(rows) - 1), "sort": True}

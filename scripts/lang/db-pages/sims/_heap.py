"""A toy heap file of an indexer's transfers table, and a toy slotted page.

Toy models. The page size (8 kB), the 24 byte page header and the 4 byte slot are
the PostgreSQL figures ("Database Page Layout"); the 200 byte row is made up.
"""
import random

PAGE, HEADER, SLOT = 8192, 24, 4
ROW = 200                      # toy: bytes per transfer row, its own header included
ROWS = 10_000                  # toy: transfers in the table
SEED = 7
BLOCK = 100                    # the block the cards ask about
BLOCK_ROWS = 20                # set by hand so block 100 and Alice return the same count
ALICE_ROWS = 20
USERS = 2000


def per_page(row=ROW):
    return (PAGE - HEADER) // (row + SLOT)


def pages_for(rows, row=ROW):
    return -(-rows // per_page(row))


def table(seed=SEED):
    """Rows in the order the indexer inserted them: (block, tx_hash, sender)."""
    rng = random.Random(seed)
    rows, block = [], 0
    while len(rows) < ROWS:
        block += 1
        n = BLOCK_ROWS if block == BLOCK else rng.randint(5, 35)
        for _ in range(min(n, ROWS - len(rows))):
            rows.append([block, "%064x" % rng.getrandbits(256), "u%04d" % rng.randrange(USERS)])
    others = [i for i, r in enumerate(rows) if r[0] != BLOCK]
    for i in rng.sample(others, ALICE_ROWS):
        rows[i][2] = "Alice"
    return [tuple(r) for r in rows]


def page_of(i, row=ROW):
    """Page number (from 1) of the row at position i of an append-only heap."""
    return i // per_page(row) + 1


def pages_holding(rows, match, row=ROW):
    """Pages that hold a matching row: what an exact list of row addresses would read."""
    return sorted({page_of(i, row) for i, r in enumerate(rows) if match(r)})


def full_scan(rows, tx_hash, row=ROW):
    """No index: read every page. Nothing says a hash appears once, so never stop early."""
    pages, found = set(), []
    for i, r in enumerate(rows):
        pages.add(page_of(i, row))
        if r[1] == tx_hash:
            found.append((page_of(i, row), i % per_page(row) + 1))
    return len(pages), found


class Page:
    """A slotted page: slots grow from the front, rows are packed from the back."""

    def __init__(self, size=PAGE):
        self.size, self.upper = size, size      # rows start at upper
        self.slots, self.data = [], {}          # slot -> [offset, length] or None

    def lower(self):
        return HEADER + SLOT * len(self.slots)

    def free(self):
        return self.upper - self.lower()

    def insert(self, value, length=ROW):
        assert self.free() >= length + SLOT, "page full"
        self.upper -= length
        self.slots.append([self.upper, length])
        self.data[len(self.slots)] = value
        return len(self.slots)                  # slot number, from 1

    def get(self, slot):
        return self.data[slot]

    def delete(self, slot):
        """Drop one row and slide the others together. Slot numbers never change."""
        self.slots[slot - 1] = None
        del self.data[slot]
        end = self.size
        for s in sorted(self.data, key=lambda s: -self.slots[s - 1][0]):
            length = self.slots[s - 1][1]
            end -= length
            self.slots[s - 1][0] = end
        self.upper = end

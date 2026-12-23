"""Every number the db-pages cards state, from the toy heap in _heap.py."""
import random

from _heap import (ALICE_ROWS, BLOCK, BLOCK_ROWS, HEADER, PAGE, ROW, ROWS, SLOT, USERS, Page,
                   full_scan, page_of, pages_for, pages_holding, per_page, table)

rows = table()
assert len(rows) == ROWS == 10_000

# Page math: 40 rows of 200 bytes to an 8 kB page, 250 pages for 10,000 rows.
assert PAGE == 8192 and per_page() == 40 and pages_for(ROWS) == 250
assert per_page() * (ROW + SLOT) + HEADER <= PAGE < (per_page() + 1) * (ROW + SLOT) + HEADER
bytes_read = pages_for(ROWS) * PAGE
assert bytes_read == 2_048_000 and bytes_read // ROW == 10_240          # "about two megabytes"
assert pages_for(ROWS + 1) == 251 and page_of(ROWS - 1) == 250 and page_of(ROWS) == 251
print("rows_per_page", per_page())
print("pages", pages_for(ROWS))
print("table_bytes", bytes_read)
print("page_of_row_10001", page_of(ROWS))

# One row by hash, no index: every page is read, and exactly one row matches.
alice = [i for i, r in enumerate(rows) if r[2] == "Alice"]
target = rows[alice[len(alice) // 2]]
read, found = full_scan(rows, target[1])
assert read == 250 and len(found) == 1
print("target_hash", target[1][:4])
print("target_block", target[0])
print("target_page", found[0][0])
print("target_slot", found[0][1])
print("scan_pages", read)

# Block 100 against Alice: the same number of rows, with exact row addresses given.
block_pages = pages_holding(rows, lambda r: r[0] == BLOCK)
alice_pages = pages_holding(rows, lambda r: r[2] == "Alice")
assert sum(r[0] == BLOCK for r in rows) == BLOCK_ROWS == ALICE_ROWS == len(alice) == 20
assert len(block_pages) == 1 and len(alice_pages) == 20
print("block_rows", BLOCK_ROWS)
print("block_pages", *block_pages)
print("alice_rows", len(alice))
print("alice_pages", *alice_pages)

# Not luck of one block or one user: over every block, and over many random sets.
per_block = {}
for i, r in enumerate(rows):
    per_block.setdefault(r[0], set()).add(page_of(i))
sizes = [len(p) for p in per_block.values()]
assert max(sizes) == 2                                                   # "one page, sometimes two"
rng = random.Random(7)
spread = [len({page_of(i) for i in rng.sample(range(ROWS), 20)}) for _ in range(5000)]
assert sum(sizes) / len(sizes) < 1.6 and sum(spread) / len(spread) > 18.5
print("mean_pages_per_block %.2f" % (sum(sizes) / len(sizes)))
print("mean_pages_for_20_scattered %.2f" % (sum(spread) / len(spread)))

# Wider rows: twice the bytes, half as many per page, twice the pages to scan.
assert per_page(400) == 20 and pages_for(ROWS, 400) == 500
print("wide_rows_per_page", per_page(400))
print("wide_pages", pages_for(ROWS, 400))

# Rewritten in sender order, the two queries swap places.
by_sender = sorted(rows, key=lambda r: r[2])
a2 = pages_holding(by_sender, lambda r: r[2] == "Alice")
b2 = pages_holding(by_sender, lambda r: r[0] == BLOCK)
assert len(a2) == 1 and len(b2) >= 18
print("sorted_by_sender_alice_pages", len(a2))
print("sorted_by_sender_block_pages", len(b2))

# The slotted page: a deleted row's space is closed up, and slot numbers stay.
p = Page()
a, b, c = p.insert("A"), p.insert("B"), p.insert("C")
assert (p.slots[0][0] > p.slots[1][0] > p.slots[2][0]) and p.lower() == HEADER + 3 * SLOT
old_c, old_free = p.slots[c - 1][0], p.free()
p.delete(b)
assert p.get(c) == "C" and p.slots[c - 1][0] == old_c + ROW and p.free() == old_free + ROW
assert p.get(a) == "A" and len(p.slots) == 3
full = Page()
for i in range(per_page()):
    full.insert(i)
assert full.free() < ROW + SLOT
print("slot_demo ok")

# Heap order is not insert order: a freed gap takes a later row (toy free-space list).
pages = [["101a", "101b", "101c"], ["102a", "102b", "102c"]]
pages[0][1] = None                                   # a row is deleted
free = [(n, s) for n, pg in enumerate(pages) for s, v in enumerate(pg) if v is None]
n, s = free[0]
pages[n][s] = "103a"                                 # the next insert fills the gap
scan = [v for pg in pages for v in pg if v]
assert scan.index("103a") < scan.index("101c") < scan.index("102a")
print("scan_order", *scan)

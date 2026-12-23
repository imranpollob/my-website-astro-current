"""The daily volume query, and one row read and written, in both layouts."""
from _table import (DAYS, NEEDED, PAGE, ROW, ROWS, WIDTHS, column_bytes, daily_volume,
                    row_scan_bytes, rows_per_page, table)

block, coin, amount = table()
rows = list(zip(block, coin, amount))                       # row store: fields side by side
by_rows = daily_volume([r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows])
by_columns = daily_volume(block, coin, amount)              # column store: three arrays
assert by_rows == by_columns
assert len({d for d, _ in by_rows}) == DAYS

per, (pages, row_bytes) = rows_per_page(), row_scan_bytes()
need, col = sum(WIDTHS[n] for n in NEEDED), column_bytes(NEEDED)
assert (per, pages, row_bytes) == (40, 25_000, 204_800_000)
assert (need, col) == (60, 60_000_000) and col < row_bytes
print("rows", ROWS)
print("row_bytes_each", ROW)
print("needed_bytes_each", need)
print("rows_per_page", per)
print("pages", pages)
print("row_scan_bytes", row_bytes)
print("column_scan_bytes", col)
print("columns_total", len(WIDTHS))
print("columns_opened", len(NEEDED))
print("ask_for_all_columns_bytes", column_bytes(WIDTHS))

# One whole row by its position: the row store reads one page, the column store
# one block from every column file.
row_reads, column_reads = 1, len(WIDTHS)
assert column_reads > row_reads
print("fetch_one_row_block_reads rows", row_reads, "columns", column_reads, "block_size", PAGE)
# One new transfer: the row store appends to one page, the column store to every file.
print("insert_one_row_places rows", 1, "columns", len(WIDTHS))

"""Back-of-envelope sizes. Every input except the block time is made up for the example."""
BLOCK_SECONDS = 12              # ethereum.org, Blocks: one block every twelve seconds
HISTORY_BLOCKS = 20_000_000     # made up
TRANSFERS_PER_BLOCK = 300       # made up
BYTES_PER_ROW = 200             # made up, indexes included
WORKER_BLOCKS_PER_SECOND = 50   # made up
WORKERS = 32                    # made up

rows = HISTORY_BLOCKS * TRANSFERS_PER_BLOCK
size_tb = rows * BYTES_PER_ROW / 1e12
head_rows = TRANSFERS_PER_BLOCK / BLOCK_SECONDS
one_days = HISTORY_BLOCKS / WORKER_BLOCKS_PER_SECOND / 86400
many_hours = HISTORY_BLOCKS / (WORKER_BLOCKS_PER_SECOND * WORKERS) / 3600

print("history_blocks", HISTORY_BLOCKS)
print("transfers_per_block", TRANSFERS_PER_BLOCK)
print("bytes_per_row", BYTES_PER_ROW)
print("rows", rows)
print("size_tb", size_tb)
print("head_rows_per_second", head_rows)
print("worker_blocks_per_second", WORKER_BLOCKS_PER_SECOND)
print("workers", WORKERS)
print("one_worker_days", round(one_days, 1))
print("many_workers_hours", round(many_hours, 1))

assert rows == 6_000_000_000 and size_tb == 1.2 and head_rows == 25
assert 4.5 < one_days < 4.7 and 3.4 < many_hours < 3.6

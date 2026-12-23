"""Throughput is block size divided by block interval. Storage is what those blocks add up to.

Croman et al., "On Scaling Decentralized Blockchains" (2016): transactions of about 250 bytes; a 4 MB block
every 10 minutes is at most 27 transactions per second; 1 MB (the limit then) is about 7.
"""
TX_BYTES = 250
MB = 1_000_000


def per_second(block_bytes, interval):
    return block_bytes / TX_BYTES / interval


assert round(per_second(1 * MB, 600)) == 7
assert int(per_second(4 * MB, 600)) == 26 and round(per_second(4 * MB, 600)) == 27
base = per_second(1 * MB, 600)
for size, interval in ((1, 600), (10, 600), (1, 60)):
    print(f"size {size} interval {interval} tps {per_second(size * MB, interval):.1f} times {per_second(size * MB, interval) / base:.0f}")
assert round(per_second(10 * MB, 600) / base) == 10 == round(per_second(1 * MB, 60) / base)

# Storage if every block is full and every byte is kept, with a block every 12 seconds (an illustration).
SECONDS_PER_YEAR = 365 * 24 * 3600
BLOCKS = SECONDS_PER_YEAR // 12
assert BLOCKS == 2_628_000
for size in (1, 10):
    tb = size * MB * BLOCKS / 1e12
    print(f"block {size} MB every 12 s blocks_per_year {BLOCKS} terabytes_per_year {tb:.1f}")
assert f"{MB * BLOCKS / 1e12:.1f}" == "2.6" and f"{10 * MB * BLOCKS / 1e12:.0f}" == "26"

"""Dead versions in a balances table, with and without one long report.

The table has 1,000 rows. Each block is one transaction that updates 50 of them. The cleaner
runs every 10 blocks. A report takes its snapshot before block 1 and stays open for 100 blocks.
Sizes are in version slots; freed slots are reused, and the file never shrinks in this toy.
"""
from _bloat import BLOCKS, EVERY, PER_BLOCK, ROWS, run

calm, calm_hist, _ = run(False)
busy, busy_hist, more = run(True)

calm_peak = max(h[1] for h in calm_hist)
assert calm_peak == ROWS + EVERY * PER_BLOCK == 1500
assert calm.dead() == 0
assert busy_hist[20][1] == 2000 == 2 * ROWS         # doubled after 20 blocks
assert busy_hist[100][1] == 6000 and busy_hist[100][2] == 5000

# The report ends. The cleaner sweeps, and the file keeps its size.
removed = busy.clean()
assert removed == 5000 and busy.dead() == 0
size_after = busy.slots
assert size_after == 6000
for n in range(BLOCKS + 1, 2 * BLOCKS + 1):
    more(n)
assert busy.slots == 6000                            # later blocks reuse the freed space

print("rows", ROWS, "per_block", PER_BLOCK, "clean_every", EVERY)
print("calm_peak_slots", calm_peak)
for n in (0, 20, 40, 60, 80, 100):
    print("report_block", n, "slots", busy_hist[n][1], "dead", busy_hist[n][2], "calm_slots", calm_hist[n][1])
print("after_report_removed", removed, "slots", size_after)
print("after_100_more_blocks_slots", busy.slots)

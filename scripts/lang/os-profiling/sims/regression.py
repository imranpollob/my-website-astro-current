"""After the upgrade: the CPU graph keeps its shape, and only the waiting grows."""
import _toy

before, after = _toy.misses_per_block(_toy.CACHE_BEFORE), _toy.misses_per_block(_toy.CACHE_AFTER)
cpu = _toy.cpu_ms()
wait_b, wait_a = before * _toy.MISS_MS, after * _toy.MISS_MS
wall_b, wall_a = cpu + wait_b, cpu + wait_a
print(f"cpu_ms {cpu:.0f}")
print(f"disk_reads_per_block before {before:.0f} after {after:.0f}")
print(f"wait_ms before {wait_b:.0f} after {wait_a:.0f}")
print(f"block_ms before {wall_b:.0f} after {wall_a:.0f}")
# The narration: about twice as long, with the same processor work, mostly waiting after.
assert 1.9 < wall_a / wall_b < 2.3
assert wait_a > wall_a / 2 and wait_b < wall_b / 8
assert 105 <= wall_b <= 115 and 225 <= wall_a <= 245

# A CPU sampler takes samples only while the thread runs. Both graphs are drawn from samples of
# the same CPU work (different random moments), so their widths match within noise.
one = {_toy.name(k): v for k, v in _toy.inclusive(_toy.sample_cpu(3000, seed=1)).items()}
two = {_toy.name(k): v for k, v in _toy.inclusive(_toy.sample_cpu(3000, seed=2)).items()}
assert "importBlock;runTxs;readState;diskRead" not in one and set(one) == set(two)
worst = max(abs(one[k] - two[k]) for k in one)
print(f"cpu_graph_worst_change {worst * 100:.1f}")
assert worst < 0.02

# Off CPU: add up the time asleep, per stack. Reading state from disk is where it sleeps.
off_b = {_toy.name(_toy.READ_STACK): wait_b * _toy.BLOCKS / 1000,
         _toy.name(("importBlock", "write", "diskSync")): 2.0 * _toy.BLOCKS / 1000}
off_a = dict(off_b)
off_a[_toy.name(_toy.READ_STACK)] = wait_a * _toy.BLOCKS / 1000
for k in sorted(off_a):
    print(f"off_cpu_seconds {k} before {off_b[k]:.1f} after {off_a[k]:.1f}")
share_a = off_a[_toy.name(_toy.READ_STACK)] / sum(off_a.values())
print(f"disk_read_share_of_import_waiting {share_a * 100:.0f}")
assert share_a > 0.95

# Restore the cache: the block time goes back.
print(f"block_ms_after_fix {wall_b:.0f}")

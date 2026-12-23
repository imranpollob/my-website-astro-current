"""Restarting the node program keeps the kernel's cache; rebooting the machine empties it."""
import copy

from _cache import PER_BLOCK, ROOM, block_reads, run_block, warm_node

cache, rng = warm_node()
upcoming = [block_reads(rng) for _ in range(20)]

# a restart: the program ends and starts again. The cache is the kernel's, so it stays.
restart = copy.deepcopy(cache)
# a reboot: memory is lost.
reboot = copy.deepcopy(cache)
reboot.reboot()

re_counts = [run_block(restart, b) for b in upcoming]
boot_counts = [run_block(reboot, b) for b in upcoming]
assert re_counts[0] * 4 < boot_counts[0] and boot_counts[0] > PER_BLOCK // 2
assert boot_counts[0] > boot_counts[4] > boot_counts[19]
assert len(cache.pages) == ROOM
print(f"reads_per_block {PER_BLOCK}")
for n in (1, 5, 20):
    print(f"block {n} disk_reads_after_restart {re_counts[n - 1]} after_reboot {boot_counts[n - 1]}")
print("series_restart " + " ".join(map(str, re_counts)))
print("series_reboot " + " ".join(map(str, boot_counts)))

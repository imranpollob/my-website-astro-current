"""One toy day of blocks: put every slow one next to what was recorded when it ran."""
import _toy as t

DAY = 86400 * 1000 // t.SLOT_MS
assert DAY == 7200
run = t.blocks(DAY)
median = t.pct([ms for ms, _ in run], 50)
slow = [(ms, hit) for ms, hit in run if ms > 2 * median]
assert all(hit for _, hit in slow)                   # every slow block met a stall

count = {name: sum(1 for _, hit in slow if name in hit) for name in t.CAUSES}
assert count["disk"] > len(slow) / 2                  # disk reads dominate
assert count["disk"] > 3 * max(n for name, n in count.items() if name != "disk")
assert (len(slow), count["disk"]) == (182, 129)      # the two numbers the card says
assert sum(count.values()) - len(slow) == 1          # one slow block had two causes
assert sum(len(hit) == 2 for _, hit in slow) == 1

print(f"day_blocks {DAY} median_ms {median:.0f} slow_blocks {len(slow)}")
for name, n in count.items():
    print(f"cause {name} {n}")
# the first twelve slow blocks, for the picture
for ms, hit in slow[:12]:
    print(f"sample {ms:.0f} {'+'.join(sorted(hit))}")

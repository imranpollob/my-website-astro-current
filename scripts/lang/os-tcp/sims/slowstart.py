"""Slow start. First reproduce HPBN's worked example, then the short's block reply."""
from _tcp import BLOCK_BYTES, IW, RTT_MS, rounds, segments

# HPBN: 64 KB from London to New York, 40 ms of server work, initial window 10.
r = rounds(65535)
new = RTT_MS + RTT_MS // 2 + 40 + RTT_MS // 2 + (len(r) - 1) * RTT_MS
reused = RTT_MS // 2 + 40 + RTT_MS // 2
print(f"hpbn: {segments(65535)} segments, rounds {r}, new {new} ms, reused {reused} ms")
assert segments(65535) == 45 and len(r) == 3 and new == 264 and reused == 96

cold = rounds(BLOCK_BYTES)
warm = rounds(BLOCK_BYTES, window=segments(BLOCK_BYTES))
small = rounds(200)                            # a balance reply
print(f"block: {BLOCK_BYTES} bytes, {segments(BLOCK_BYTES)} segments, initial window {IW}")
print(f"cold rounds {cold}, warm rounds {warm}")
print(f"small reply rounds {small}")
# After a quiet spell the window may be back at the initial window (RFC 5681, restart window).
idle = rounds(BLOCK_BYTES, window=min(IW, segments(BLOCK_BYTES)))
print(f"after idle rounds {idle}")
assert cold == [10, 20, 40, 67] and len(warm) == 1 and len(small) == 1 and idle == cold

"""The shape of the toy's block times: a tall bunch and a long right tail."""
import _toy as t

run = t.blocks()
times = [ms for ms, _ in run]
p50, p99 = t.pct(times, 50), t.pct(times, 99)
slow = sum(1 for _, hit in run if hit) / len(run)

assert 290 < p50 < 310                         # "about three tenths of a second"
assert 7.5 < p99 / p50 < 8.5                   # "eight times longer than usual"
assert sum(ms < 400 for ms in times) > 0.97 * len(times)   # "nearly all bunch at three tenths"
assert 2000 < p99 < 3000
assert 0.02 < slow < 0.03                      # a few blocks in a hundred meet a stall
assert max(times) > p99

print(f"blocks {len(run)} p50_ms {p50:.0f} p99_ms {p99:.0f} max_ms {max(times):.0f}")
print(f"stalled_share_percent {100 * slow:.1f}")
width = 100
for lo in range(0, int(max(times)) + width, width):
    n = sum(1 for ms in times if lo <= ms < lo + width)
    print(f"bin {lo} {n}")

# sixty blocks in a row for the first picture, taken from the same run
best = max(range(0, 2000), key=lambda i: sum(1 for ms, _ in run[i:i + 60] if ms > 2000))
window = times[best:best + 60]
assert sum(1 for ms in window if ms > 2000) >= 3 and sum(1 for ms in window if ms < 400) > 50
print("series " + " ".join(f"{ms:.0f}" for ms in window))

"""Three ways to count one hundred a minute: fixed window, sliding log, two-counter estimate."""
import random

from _limit import FixedWindow, SlidingCounter, SlidingLog, most_in_any_window

LIMIT = 100
print(f"limit {LIMIT} a minute")

# A hundred requests in the last second of a minute, a hundred as the next begins.
seam = [59_000 + 9 * i for i in range(100)] + [60_000 + 9 * i for i in range(100)]
assert seam[99] < 60_000 and seam[-1] < 61_000
for name, cls in (("fixed", FixedWindow), ("log", SlidingLog), ("counter", SlidingCounter)):
    lim = cls(LIMIT)
    got = [t for t in seam if lim.allow(t)]
    before = sum(t < 60_000 for t in got)
    print(f"{name}: passed {before} then {len(got) - before}, most in any 60s {most_in_any_window(got)}")
    if name == "fixed":
        assert len(got) == 2 * LIMIT and got[-1] - got[0] < 2000
    if name == "log":
        assert len(got) == LIMIT
    if name == "counter":
        assert before == LIMIT and len(got) - before <= 2

# Cloudflare's worked example: limit 50, 42 last minute, 18 this minute, 15 seconds in.
c = SlidingCounter(50)
c.counts = {0: 42, 1: 18}
est = c.estimate_times_window(75_000) / 60_000
print(f"cloudflare example: 42 x 0.75 + 18 = {est}")
assert est == 49.5

# The estimate's worst case: all of last minute came at its end.
c = SlidingCounter(LIMIT)
a = [59_000] * 100
b = [90_000] * 100
got = [t for t in a + b if c.allow(t)]
late = sum(t == 90_000 for t in got)
print(f"counter worst case: 100 at 59s, then at 90s passed {late}, most in any 60s {most_in_any_window(got)}")
assert late == 50 and most_in_any_window(got) == 150

# The sliding log holds the limit over every 60s stretch, on random traffic too.
rng = random.Random(7)
worst_log = worst_fixed = 0
for _ in range(300):
    t, stream = 0, []
    for _ in range(600):
        t += rng.choice([0, 0, 5, 20, 100, 500, 4000])
        stream.append(t)
    for cls in (SlidingLog, FixedWindow):
        lim = cls(LIMIT)
        most = most_in_any_window([x for x in stream if lim.allow(x)])
        if cls is SlidingLog:
            worst_log = max(worst_log, most)
        else:
            worst_fixed = max(worst_fixed, most)
print(f"random traffic, most in any 60s: log {worst_log}, fixed {worst_fixed}")
assert worst_log == LIMIT and LIMIT < worst_fixed <= 2 * LIMIT

# Memory per client at the limit: one stored time per request let in, against two counts.
log = SlidingLog(LIMIT)
for i in range(1000):
    log.allow(i)
print(f"stored for one busy client: log {len(log.times)} times, counter 2 numbers")
assert len(log.times) == LIMIT

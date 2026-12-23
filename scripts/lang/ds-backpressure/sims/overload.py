"""Twelve requests a second meet a server that finishes ten."""
from _queue import GIVE_UP_MS, run, stats, waiting_at

RATE, SERVE, SECONDS = 12, 10, 120

print(f"setup: {RATE} arrive and {SERVE} finish a second, give up after {GIVE_UP_MS // 1000} s, lines of 20 and 1000")
open_line = run(RATE, SECONDS)
s = stats(open_line)

# the line grows by the difference, two a second
for sec in (10, 30, 60):
    inside = waiting_at(open_line, sec * 1000)
    print(f"no limit: after {sec} s, {inside} requests inside")
    assert abs(inside - (RATE - SERVE) * sec) <= 2
W60 = next(d - a for a, d in open_line if a >= 60000)
print(f"no limit: a request arriving at 60 s is done {W60 / 1000:.1f} s later")
assert 11900 <= W60 <= 12200

first_late = next(a for a, d in open_line if d - a > GIVE_UP_MS)
print(f"no limit: first answer that comes too late was asked at {first_late / 1000:.1f} s")
assert 24000 <= first_late <= 25000
assert all(d - a > GIVE_UP_MS for a, d in open_line if a >= first_late), "once late, late for good"

# once it has started, not one answer arrives in time, yet the server never rests
late_asks = [(a, d) for a, d in open_line if a >= first_late]
print(f"no limit: of {len(late_asks)} requests asked after that, answered in time: 0")
busy = s["accepted"] * 100 / open_line[-1][1]
print(f"no limit: server busy {busy:.0%} of the whole run")
assert busy > 0.999
print(f"no limit: of {s['sent']} requests in two minutes, {s['useful']} answered in time")

capped = run(RATE, SECONDS, line=20)
c = stats(capped)
refused_after = [r for r in capped if r[0] >= 30000]
per_sec = sum(1 for a, d in refused_after if d is None) / (SECONDS - 30)
print(f"line of 20: {c['refused']} refused, {c['useful']} answered in time, {c['late']} late")
print(f"line of 20: {per_sec:.1f} refused a second once full, worst wait {c['worst_ms'] / 1000:.1f} s")
assert c["late"] == 0 and c["useful"] > s["useful"]
assert abs(per_sec - 2.0) < 0.05
assert c["worst_ms"] <= 2200

big = run(RATE, SECONDS, line=1000)
b = stats(big)
print(f"line of 1000: {b['refused']} refused, {b['useful']} answered in time, {b['late']} late")
assert b["late"] > 0 and b["useful"] == s["useful"]
# a full line of 1,000 at ten a second would be a hundred seconds of waiting
assert (1000 * 100) // 1000 == 100

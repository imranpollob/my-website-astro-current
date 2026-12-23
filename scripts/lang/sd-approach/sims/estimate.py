"""The back-of-envelope chain on the cards, the billion-user trap, and the suggested time split."""
from _facts import *

day = per_day(USERS)
avg, peak = avg_rate(USERS), peak_rate(USERS)
assert day == 10_000 and SECONDS_PER_DAY == 86_400
assert round(float(avg), 2) == 0.12 and round(float(peak), 2) == 0.35
assert float(peak) < 1                                    # "under one a second"
assert round(1 / float(avg), 2) == 8.64                   # one check every 8.64 seconds: "about nine"
assert round(1 / float(peak), 1) == 2.9                   # one every 2.9 seconds at peak: "about three"
print("shop per day", day)
print("shop average per second %.4f" % float(avg))
print("shop peak per second %.4f" % float(peak))
print("seconds between checks %.2f" % (1 / float(avg)))

big_avg, big_peak = avg_rate(BILLION), peak_rate(BILLION)
assert per_day(BILLION) == 10_000_000_000
assert round(float(big_avg)) == 115_741                  # "over one hundred thousand a second"
assert big_avg / avg == 1_000_000                         # "a million times more"
assert big_peak / peak == 1_000_000
print("billion per day", per_day(BILLION))
print("billion average per second %d" % round(float(big_avg)))
print("billion peak per second %d" % round(float(big_peak)))
print("billion over shop", int(big_avg / avg))

# headroom against one hard drive (200 operations a second, from the Google SRE Workbook chapter), if a check were one disk operation
room = HDD_OPS / float(peak)
assert HDD_OPS > 100 * float(peak) and room > 500       # "hundreds of times"
print("disk operations a second", HDD_OPS)
print("headroom over peak %d" % int(room))

assert sum(m for _, m in STEPS) == ROUND_MINUTES == 45
assert [m for _, m in STEPS] == [5, 5, 5, 10, 15, 5]
for name, m in STEPS:
    print("step %s %d" % (name, m))
print("round minutes", ROUND_MINUTES)

# made-up targets and rows shown on the cards
assert 0 < SPEED_PCT < 100 and SPEED_MS == 300
print("speed target %d in 100 under %d ms" % (SPEED_PCT, SPEED_MS))
for pid in sorted(AMOUNTS):
    who, amt, status = AMOUNTS[pid]
    print("row %s %s %d %s" % (pid, who, amt, status))

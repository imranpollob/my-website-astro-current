import _facts as f

print(f"{f.BIG_REPLY_BYTES} bytes a reply at {f.PEAK:.0f} a second: {f.BIG_MBS:.1f} megabytes a second = {f.BIG_GBITS:.2f} gigabits a second")
print(f"one gigabit a second is {f.NET_MBS:g} megabytes a second")
print(f"slip: compare {f.BIG_MBS:.0f} with {f.NET_GBPS * 1000} and it seems to fit; the truth is {f.BIG_GBITS / f.NET_GBPS:.1f} times the link")
assert round(f.BIG_MBS) == 694 and round(f.BIG_GBITS, 1) == 5.6
assert f.BIG_MBS < f.NET_GBPS * 1000                 # the slip says it fits
assert f.BIG_GBITS > 5 * f.NET_GBPS                  # in truth it is over five times too much
assert f.BIG_MBS > f.NET_MBS * 5                     # same fact in bytes: far above one hundred twenty five

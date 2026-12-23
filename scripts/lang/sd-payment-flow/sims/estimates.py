"""Back of the envelope for a shop platform. Every input is made up for the example."""

PER_DAY = 1_000_000
PEAK = 10
ROWS = 5            # history rows per payment
ROW_BYTES = 500

DAY_SECONDS = 24 * 60 * 60
avg = PER_DAY / DAY_SECONDS
peak = avg * PEAK
per_day_bytes = PER_DAY * ROWS * ROW_BYTES
per_year_tb = per_day_bytes * 365 / 1e12
assert round(avg) == 12 and 110 < peak < 120
assert 0.5 < per_year_tb < 1.0      # "under one terabyte a year"
print(f"per day {PER_DAY}")
print(f"seconds per day {DAY_SECONDS}")
print(f"average per second {avg:.1f}")
print(f"peak factor {PEAK}")
print(f"peak per second {peak:.0f}")
print(f"rows {ROWS} of {ROW_BYTES} bytes")
print(f"gigabytes per day {per_day_bytes / 1e9:.1f}")
print(f"terabytes per year {per_year_tb:.2f}")

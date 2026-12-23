import _facts as f

print(f"rows per day {f.WRITES_DAY} bytes per row {f.ROW_BYTES}")
print(f"bytes per day {f.DAY_BYTES}")
print(f"gigabytes per year {f.YEAR_GB:.0f}")
for y in range(1, 6):
    print(f"year {y} terabytes {f.YEAR_BYTES * y / 1e12:.2f}")
print(f"write average per second {f.WRITE_AVG:.1f} peak {f.WRITE_PEAK:.1f}")
assert f.WRITES_DAY == 10_000_000 and f.DAY_BYTES == 2_000_000_000          # two gigabytes a day
assert round(f.YEAR_GB) == 730                                              # about seven hundred thirty gigabytes
assert round(f.FIVE_TB, 2) == 3.65 and f.FIVE_TB < f.DISK_TB                # five years fit one four terabyte disk
assert round(f.WRITE_AVG) == 116 and round(f.WRITE_PEAK) == 347
assert round(f.YEAR_GB / 1000, 1) == 0.7 and round(f.YEAR_GB / 1000 * 10, 0) == 7  # the seven terabyte distractor is ten times too big

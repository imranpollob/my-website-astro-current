import _facts as f

print(f"reads peak {f.PEAK:.0f} per second, disks of {f.DISK_IOPS} operations a second: {f.PEAK / f.DISK_IOPS:.2f} -> {f.READ_DISKS}")
print(f"writes peak {f.WRITE_PEAK:.0f} per second -> {f.WRITE_PEAK / f.DISK_IOPS:.2f} -> {f.WRITE_DISKS}")
print(f"network {f.PEAK_MBS:.1f} megabytes = {f.PEAK_MBITS:.0f} megabits a second = {f.NET_PCT:.1f} percent of {f.NET_GBPS} gigabit")
print(f"a year of rows {f.YEAR_GB:.0f} gigabytes over {f.RAM_GB} gigabytes of memory -> {f.RAM_MACHINES} machines")
assert f.READ_DISKS == 35 and f.WRITE_DISKS == 2
assert round(f.PEAK_MBS, 1) == 13.9 and round(f.PEAK_MBITS) == 111 and round(f.NET_PCT) == 11
assert f.RAM_MACHINES == 12
assert f.NET_MBS == 125.0

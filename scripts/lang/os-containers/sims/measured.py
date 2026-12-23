"""Checks what the card says about the saved one-off measurement in ../measured/throttle.txt."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
rows, head = {}, {}
for line in open(os.path.join(HERE, "..", "measured", "throttle.txt")):
    if line.startswith("#"):
        h = line[1:].split()
        head.update(zip(h[::2], h[1::2]))
        continue
    p = line.split()
    rows[p[0]] = dict(zip(p[1::2], p[2::2]))
free, lim = rows["no_limit"], rows["two_cpus"]
a, b = int(free["median_ms"]), int(lim["median_ms"])
assert lim["cpu_max"] == "200000" and lim["period_us"] == "100000" and free["cpu_max"] == "max"
assert 190 <= a <= 230                        # "about two tenths of a second"
assert 750 <= b <= 850                        # "about eight tenths of a second"
assert int(free["throttled_periods"]) == 0 and int(lim["throttled_periods"]) == 8
assert head["workers"] == "8" and head["cpu_seconds_each"] == "0.2"      # "eight ... two tenths of a second"
print(f"workers {head['workers']} cpu_ms_each {round(1000 * float(head['cpu_seconds_each']))} "
      f"logical_cpus {head['logical_cpus']} kernel {head['kernel'].split('-')[0]}")
print(f"no_limit_ms {a} two_cpus_ms {b} throttled_periods {lim['throttled_periods']}")

import math
import _facts as f

print(f"per day {f.PER_DAY}")
print(f"seconds in a day {f.DAY_S}")
print(f"average per second {f.AVG:.1f}")
print(f"peak per second {f.PEAK:.1f}")
print(f"rounded day {f.ROUND_DAY_S} average {f.ROUND_AVG:.0f} peak {f.ROUND_PEAK:.0f}")
assert f.PER_DAY == 200_000_000 and f.DAY_S == 86_400
assert round(f.AVG, -2) == 2300 and round(f.AVG) == 2315            # "about two thousand three hundred"
assert round(f.PEAK, -3) == 7000 and round(f.PEAK) == 6944          # "about seven thousand"
assert round(f.ROUND_AVG) == 2000 and round(f.ROUND_PEAK) == 6000
assert math.floor(math.log10(f.AVG)) == math.floor(math.log10(f.ROUND_AVG)) == 3   # same order of magnitude
assert abs(f.ROUND_AVG / f.AVG - 1) < 0.15                                         # the shortcut is within fifteen percent
assert sum(f.HOURS) == 24.0 or abs(sum(f.HOURS) - 24) < 1e-9
assert max(f.HOURS) == f.PEAK_FACTOR == 3.0 and abs(sum(f.HOURS) / 24 - 1) < 1e-9
for cap in (1.0, 3.0):
    b = f.backlog(cap)
    print(f"capacity {cap} x average: busiest backlog {max(b):.1f} hours at hour {b.index(max(b))}")
b1 = f.backlog(1.0)
assert round(max(b1), 1) == 5.9 and b1.index(max(b1)) == 20      # wait of about six hours by hour twenty
assert max(f.backlog(3.0)) == 0.0
print("backlog at average " + " ".join(f"{x:.1f}" for x in b1))
print("hourly " + " ".join(str(h) for h in f.HOURS))
print("sensitivity " + " ".join(f"{a}:{v:.0f}" for a, v in f.SENS))
assert [round(v) for _, v in f.SENS] == [1157, 2315, 4630]
assert all(q > 0 for q in b1[8:])        # once the line starts at hour eight it never clears in the toy day

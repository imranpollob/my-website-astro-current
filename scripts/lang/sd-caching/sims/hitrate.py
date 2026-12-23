"""Average wait of a cache in a toy model: hit rate times cache time plus miss rate times source time."""
import random
from fractions import Fraction as F
from _facts import CACHE_MS, SOURCE_MS, HIT_RATES


def avg(h):
    h = F(h, 100)
    return h * CACHE_MS + (1 - h) * SOURCE_MS


def fmt(x):
    return f"{float(x):.2f}".rstrip("0").rstrip(".")


for h in HIT_RATES:
    print(f"avg {h} {fmt(avg(h))}")
assert fmt(avg(50)) == "25.5" and fmt(avg(90)) == "5.9" and fmt(avg(95)) == "3.45" and fmt(avg(99)) == "1.49"
assert avg(0) == SOURCE_MS and avg(100) == CACHE_MS
# a better hit rate always helps
assert all(avg(a) > avg(b) for a, b in zip(HIT_RATES, HIT_RATES[1:]))
# 90 to 99 percent: misses fall tenfold, the average wait falls almost four times
miss = lambda h, n=1000: n * (100 - h) // 100
print(f"misses per 1000 at 90 {miss(90)} at 95 {miss(95)} at 99 {miss(99)}")
assert miss(90) == 10 * miss(99) and miss(95) == 5 * miss(99)
ratio = avg(90) / avg(99)
print(f"faster 90 to 99 {float(ratio):.2f}")
assert f"{float(ratio):.2f}" == "3.96"
# no cache against 99 percent: about thirty three times
print(f"faster none to 99 {float(avg(0) / avg(99)):.0f}")
assert round(float(avg(0) / avg(99))) == 34
# a random run agrees with the formula
rng = random.Random(7)
for h in HIT_RATES:
    total = sum(CACHE_MS if rng.random() < h / 100 else SOURCE_MS for _ in range(200000))
    assert abs(total / 200000 - float(avg(h))) < 0.05 * float(avg(h)), h
print("random runs agree")
# dropping from 99 to 95 sends five times as much to the database
print(f"database load 99 to 95 x{miss(95) // miss(99)}")
assert miss(95) // miss(99) == 5

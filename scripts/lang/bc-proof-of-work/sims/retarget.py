"""Bitcoin's difficulty adjustment, as an integer port of CalculateNextWorkRequired."""
from _pow import INTERVAL, POW_LIMIT, SPACING, TIMESPAN, retarget

DAY = 86400
assert INTERVAL == 2016 and SPACING == 600 and TIMESPAN == 14 * DAY
old = POW_LIMIT // 1000  # a toy starting point, well below the cap


for name, power in (("same", 1), ("double", 2), ("tenfold", 10), ("tenth", 0.1)):
    span = round(TIMESPAN / power)  # how long 2016 blocks take at this much hash power
    ratio = retarget(old, span) / old  # new target over old target
    # Block time afterwards: ten minutes, divided by the power, divided by the target ratio.
    print(f"{name} days {span / DAY:g} target {ratio:.4g} minutes {10 / power / ratio:.4g}")

assert retarget(old, TIMESPAN) == old
assert abs(retarget(old, TIMESPAN // 2) * 2 - old) <= 2  # one week: target halves
assert retarget(old, TIMESPAN // 10) == retarget(old, TIMESPAN // 4) == old // 4  # at most 4 times harder
assert retarget(old, TIMESPAN * 10) == retarget(old, TIMESPAN * 4) == old * 4  # at most 4 times easier
assert retarget(POW_LIMIT, TIMESPAN * 2) == POW_LIMIT  # never easier than the cap

# Ten times the power, one period later: blocks came every 4 minutes, and the next step reaches a tenth.
first = retarget(old, TIMESPAN // 10)
block = SPACING * old // first // 10  # seconds per block at ten times the power
assert block == 4 * 60
period = INTERVAL * block  # seconds for the next 2016 blocks
second = retarget(first, period)
assert abs(second / old - 0.1) < 0.001
print(f"tenfold next days {period / DAY:g} target {second / old:.3g}")
print(f"interval {INTERVAL} spacing {SPACING // 60} weeks {TIMESPAN // (7 * DAY)} clamp {old // retarget(old, 1)}")
print(f"double before {SPACING / 60 / 2:g}")

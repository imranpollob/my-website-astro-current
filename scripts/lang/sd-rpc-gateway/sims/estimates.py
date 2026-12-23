"""Back-of-envelope sizes. Every input is made up for the example."""
import math

CALLS_PER_DAY = 500_000_000
PEAK_FACTOR = 3
NODE_CALLS_PER_SECOND = 1_000

average = CALLS_PER_DAY / 86_400
peak = average * PEAK_FACTOR
nodes = math.ceil(peak / NODE_CALLS_PER_SECOND)

assert 5750 < average < 5850          # "about five thousand eight hundred"
assert 17_000 <= peak < 17_500        # "about seventeen thousand"
assert nodes == 18

print(f"calls per day {CALLS_PER_DAY}")
print(f"average per second {average:.0f}")
print(f"peak factor {PEAK_FACTOR}")
print(f"peak per second {peak:.0f}")
print(f"one node per second {NODE_CALLS_PER_SECOND}")
print(f"nodes at peak {nodes}")

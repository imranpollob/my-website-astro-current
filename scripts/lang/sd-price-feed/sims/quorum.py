"""With two sources the median is their average, as in the Synthetix incident of June 2019."""
from _facts import MIN_SOURCES, SYNTHETIX_FACTOR, SYNTHETIX_LIVE, mean, median

pair = [100, 100 * SYNTHETIX_FACTOR]            # toy units, one right and one a thousand times high
assert len(pair) == SYNTHETIX_LIVE
assert median(pair) == mean(pair) == 50050
assert len(pair) < MIN_SOURCES
three = pair + [100]
assert median(three) == 100
print(f"two sources {pair[0]} and {pair[1]}: median {median(pair):.0f} average {mean(pair):.0f}")
print(f"three sources: median {median(three):.0f}")
print(f"minimum {MIN_SOURCES}")

# three of five copy one market: the median follows them
q = [10000, 10000, 8000, 8000, 8000]
assert median(q) == 8000
print("three of five copy one broken market: median 80.00 true 100.00")

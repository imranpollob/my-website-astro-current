"""How often do two blocks arrive at once? A 2013 measurement, its model, and our toy race."""
from _net import race

# Decker and Wattenhofer, "Information Propagation in the Bitcoin Network", IEEE P2P 2013.
# Observed: 169 forks in the 10,000 blocks from height 180,000.
FORKS, BLOCKS = 169, 10_000
assert f"{FORKS / BLOCKS:.2%}" == "1.69%"
one_in = round(BLOCKS / FORKS)
assert one_in == 59
print(f"measured forks {FORKS} blocks {BLOCKS} one in {one_in}")
# Their model (equation 3): the integral of the uninformed share is 11.37 s, blocks every 633.68 s.
model = 1 - (1 - 1 / 633.68) ** 11.37
assert f"{model:.2%}" == "1.78%"
print(f"model {model:.2%}")
MEAN_DELAY = 12.6   # their mean time until a node receives a block, in seconds (median 6.5)
print(f"mean delay {MEAN_DELAY} median 6.5")

# Toy race: ten equal miners, every block takes the mean delay to reach the others.
N = 200_000
rows = []
for interval in (600, 60, 15):
    stale, branches = race(interval, MEAN_DELAY, N)
    share = stale / (N + 1)
    rows.append(share)
    print(f"toy interval {interval} delay {MEAN_DELAY} blocks {N} stale {stale} percent {100 * share:.1f}")
assert rows[0] < rows[1] < rows[2]                      # faster blocks, more stale blocks
assert 0.015 < rows[0] < 0.022                          # the same order as the measured 1.69%
assert rows[1] > 8 * rows[0] and rows[2] > 2 * rows[1]
assert (round(100 * rows[0]), round(100 * rows[1]), round(100 * rows[2])) == (2, 16, 41)

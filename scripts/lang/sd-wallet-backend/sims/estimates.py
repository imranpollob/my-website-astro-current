"""The made-up load numbers on the cards, and the cost of polling every address."""
from _facts import SLOT_SECONDS

USERS = 5_000_000       # daily users (made up)
OPENS = 5               # app opens per user per day (made up)
READS = 12              # balance reads per open (made up: 3 chains, 4 tokens each)
CHAINS = 3              # addresses per user, one per chain (made up)
PEAK = 3                # peak to average (made up)

avg = USERS * OPENS * READS / 86_400
peak = avg * PEAK
watched = USERS * CHAINS
poll = USERS / SLOT_SECONDS  # ask about every Ethereum address once per block
assert round(avg, -2) == 3500
assert 10_000 < peak < 10_500
assert watched == 15_000_000
assert round(poll, -3) == 417_000
assert round(poll / peak) == 40
print(f"users {USERS} opens {OPENS} reads {READS} chains {CHAINS} peakfactor {PEAK}")
print(f"average {round(avg)} peak {round(peak)}")
print(f"watched {watched}")
print(f"poll {round(poll)} ratio {round(poll / peak)}")

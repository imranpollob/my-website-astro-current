"""Made-up load for the example, and what it means for one hot wallet."""
from _facts import SLOT_SECONDS

PER_DAY = 100_000
PEAK_FACTOR = 5
STUCK_SECONDS = 60

avg = PER_DAY / 86_400
peak = avg * PEAK_FACTOR
per_block = peak * SLOT_SECONDS
behind = peak * STUCK_SECONDS

assert 1.0 < avg < 1.3          # "about one a second"
assert 65 <= per_block <= 75    # "about seventy arrive in one block"
assert 340 <= behind <= 360     # "about three hundred and fifty" after a minute stuck

print(f"per day {PER_DAY}")
print(f"average per second {avg:.1f}")
print(f"peak factor {PEAK_FACTOR}")
print(f"peak per second {peak:.1f}")
print(f"slot seconds {SLOT_SECONDS}")
print(f"per block {per_block:.0f}")
print(f"waiting after {STUCK_SECONDS} seconds {behind:.0f}")

"""Three zones, each run at two thirds of its load tested capacity; one zone is lost."""
from fractions import Fraction as F

import _facts

ZONES = _facts.AWS_ZONES
before = F(2, 3)                      # of tested capacity, per zone
assert int(before * 100) == _facts.AWS_ZONE_LOAD_PERCENT
total = before * ZONES
after = total / (ZONES - 1)
assert after == 1                     # the two survivors are exactly full, with nothing new launched
print(f"zones {ZONES} before {int(before * 100)} after {int(after * 100)}")

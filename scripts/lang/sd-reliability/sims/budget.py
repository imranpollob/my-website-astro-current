"""Error budgets: how long a service may be fully down in 30 days, and a toy month that spends one."""
from fractions import Fraction as F

import _facts

MONTH_MIN = _facts.DAYS * 24 * 60


def budget_min(slo):
    return (1 - F(slo) / 100) * MONTH_MIN


for slo in ("99", "99.9", "99.99"):
    m = budget_min(slo)
    assert m == _facts.SRE_TABLE_MIN_PER_MONTH[slo]      # matches the SRE availability table
    print(f"slo {slo} budget minutes {float(m):g}")
assert budget_min("99") / budget_min("99.9") == 10 == budget_min("99.9") / budget_min("99.99")

# the card says "about seven hours" and "just over four minutes"
assert round(budget_min("99") / 60) == 7 and 4 < budget_min("99.99") < 5

# a toy month at 99.9%: full outages, in minutes
INCIDENTS = [("bad launch", 20), ("database switch", 8), ("bad setting", 15)]
left = budget_min("99.9")
for name, mins in INCIDENTS:
    left -= mins
    print(f"incident {mins} left {float(left):.1f} name {name}")
assert sum(m for _, m in INCIDENTS) == 43 and 0 < left < 1      # "the budget is spent"

# request based, the same target: 1000 requests may hold 1 failure
good, total = 999, 1000
assert F(good, total) == F("99.9") / 100
print(f"sli good {good} total {total}")

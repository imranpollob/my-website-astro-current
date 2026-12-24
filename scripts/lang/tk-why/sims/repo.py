"""Toy model (labelled): an intraday repo between two banks, and a collateral call. Millions of dollars.

The rate is made up for the arithmetic only. Interest is counted by the minute (actual/360, toy).
"""

LOAN = 100_000_000
RATE_PCT = 5                    # toy annual rate, percent
RATE = RATE_PCT / 100
START, END = 10 * 60, 15 * 60   # 10:00 to 15:00, in minutes after midnight
minutes = END - START
assert minutes == 300

interest = LOAN * RATE * minutes / (360 * 24 * 60)
repaid = LOAN + interest
assert round(interest, 2) == 2893.52
assert round(repaid, 2) == 100002893.52

# Collateral call: the lender wants bonds worth 102 per 100 lent (a 2 percent cushion, toy).
CUSHION_PCT = 102
FALL_PCT = 4
CUSHION = CUSHION_PCT / 100
LOAN_M = LOAN / 1e6             # 100
required = LOAN_M * CUSHION
bonds = 102.0
assert bonds >= required - 1e-9
fallen = bonds * (100 - FALL_PCT) / 100
shortfall = required - fallen
assert round(fallen, 2) == 97.92
assert round(shortfall, 2) == 4.08

print(f"loan {LOAN} minutes {minutes} interest {interest:.2f} repaid {repaid:.2f}")
print(f"start hour {START // 60} end hour {END // 60} toy rate percent {RATE_PCT}")
print(f"cushion percent {CUSHION_PCT} fall percent {FALL_PCT}")
print(f"required {required:g} bonds {bonds:g} fall 4 percent to {fallen:.2f} call {shortfall:.2f}")

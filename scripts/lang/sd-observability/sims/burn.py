"""Error budget burn rate, as the SRE workbook defines it."""
from _facts import PAGE_BURN, SLO, WINDOW_DAYS

WINDOW_HOURS = WINDOW_DAYS * 24
ALLOWED = 1 - SLO                                   # share of requests that may fail
PAGE_ERRORS = PAGE_BURN * ALLOWED                   # error share that means burn rate 14.4
SPENT_IN_HOUR = PAGE_BURN * 1 / WINDOW_HOURS
HOURS_TO_EMPTY = WINDOW_HOURS / PAGE_BURN

assert round(100 * SPENT_IN_HOUR, 6) == 2
assert round(100 * PAGE_ERRORS, 6) == 1.44 and round(HOURS_TO_EMPTY, 6) == 50

if __name__ == "__main__":
    print(f"SLO {100 * SLO:g}% over {WINDOW_DAYS} days: {100 * ALLOWED:g}% may fail")
    print(f"burn rate {PAGE_BURN}: {100 * PAGE_ERRORS:g}% failing, {100 * SPENT_IN_HOUR:g}% of the budget gone in 1 hour, all of it in {HOURS_TO_EMPTY:g} hours")

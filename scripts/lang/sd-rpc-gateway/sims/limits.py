"""A per key budget where each method has its own price.

The prices and the free allowance are Alchemy's published ones (see _facts.py);
the limiter itself is a toy token bucket like the one in part seven.
"""
from _facts import FREE_UNITS_PER_SECOND, UNITS, WINDOW_SECONDS

budget = FREE_UNITS_PER_SECOND * WINDOW_SECONDS


def burst(method):
    """Spend a full bucket on one method: how many pass, and the status of the next."""
    left, passed = budget, 0
    while left >= UNITS[method]:
        left -= UNITS[method]
        passed += 1
    return passed, 429


assert budget == 3000
assert burst("eth_blockNumber") == (300, 429)
assert burst("eth_getLogs") == (50, 429)
assert UNITS["eth_getLogs"] == 6 * UNITS["eth_blockNumber"]   # "six times faster"

print(f"budget {budget} per {WINDOW_SECONDS} seconds")
for method, units in UNITS.items():
    print(f"{method} costs {units} passes {burst(method)[0]}")

"""What the bonus changes: which loans are worth liquidating, what the borrower loses, how far the price may still fall."""
from fractions import Fraction as F

from _market import *

CRASH_GAS = 300_00


def profit(debt, bonus_bp, gas):
    repay = F(debt * CLOSE_BP, 10_000)
    return repay * (10_000 + bonus_bp) / 10_000 * (10_000 - SWAP_COST_BP) / 10_000 - repay * (10_000 + FLASH_FEE_BP) / 10_000 - gas


def smallest_debt(bonus_bp, gas):
    """The smallest debt, in whole dollars, whose liquidation makes money."""
    lo, hi = 0, 10_000_000
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if profit(mid * 100, bonus_bp, gas) > 0 else (mid, hi)
    return hi


trig = F(10_000, THRESHOLD_BP)                # collateral over debt at health one: 1.25
for bonus in (200, 500, 1000):
    fall = 1 - F(10_000 + bonus, 10_000) / trig
    print(f"bonus {bonus // 100}: smallest debt worth it {smallest_debt(bonus, GAS)}, "
          f"at crash gas {smallest_debt(bonus, CRASH_GAS)}, alice loses {ALICE_DEBT * CLOSE_BP // 10_000 * bonus // 10_000 // 100}, "
          f"price may fall {float(fall) * 100:.1f} percent more")
assert smallest_debt(200, GAS) > smallest_debt(500, GAS) > smallest_debt(1000, GAS)
assert smallest_debt(500, CRASH_GAS) > 5 * smallest_debt(500, GAS)

"""A toy lending market. All money is in whole cents, collateral in thousandths of an ether,
so "health exactly one" is exact. Every number below is a choice of the toy, not of any real protocol."""
from fractions import Fraction as F

THRESHOLD_BP = 8000      # 80 percent of the collateral value counts towards health
BONUS_BP = 500           # the liquidator takes collateral worth 5 percent more than it repays
CLOSE_BP = 5000          # one call may repay half of the debt
SWAP_COST_BP = 30        # selling the seized ether costs 0.30 percent
FLASH_FEE_BP = 5         # flash loan fee 0.05 percent
GAS = 30_00              # one liquidation transaction costs 30 dollars of gas

# Alice: 10 ether locked, 12,000 dollars borrowed
ALICE_ETH = 10_000       # thousandths of an ether
ALICE_DEBT = 12_000_00   # cents
START_PRICE = 2_000_00   # cents per ether
DROP_PRICE = 1_450_00


class Reverted(Exception):
    pass


def value(eth_milli, price):
    """Collateral value in cents (exact)."""
    return F(eth_milli * price, 1000)


def health(eth_milli, debt, price):
    return value(eth_milli, price) * F(THRESHOLD_BP, 10_000) / debt


def trigger_price(eth_milli, debt):
    """Health is below one for every price under this one (cents per ether, exact)."""
    return F(debt * 1000 * 10_000, eth_milli * THRESHOLD_BP)


def liquidate(eth_milli, debt, price, repay, bonus_bp=BONUS_BP):
    """What the market contract does. Returns (ether left, debt left, ether seized), exact."""
    if health(eth_milli, debt, price) >= 1:
        raise Reverted("health is not below one")
    if repay * 10_000 > debt * CLOSE_BP:
        raise Reverted("over the close limit")
    seized = F(repay) * (10_000 + bonus_bp) / 10_000 / price * 1000
    if seized > eth_milli:
        raise Reverted("not enough collateral")
    return eth_milli - seized, debt - repay, seized

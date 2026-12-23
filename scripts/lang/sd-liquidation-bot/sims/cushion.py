"""When does a liquidation still help? Only while the collateral is worth more than debt times one plus the bonus."""
from fractions import Fraction as F

from _market import *

B = F(10_000 + BONUS_BP, 10_000)
helps = harms = 0
for p in range(600, 1500):
    price = p * 100
    repay = min(ALICE_DEBT // 2, int(value(ALICE_ETH, price) / B))
    eth, debt, _ = liquidate(ALICE_ETH, ALICE_DEBT, price, repay)
    before, after = health(ALICE_ETH, ALICE_DEBT, price), health(eth, debt, price)
    if value(ALICE_ETH, price) > ALICE_DEBT * B:
        assert after > before
        helps += 1
    elif value(ALICE_ETH, price) < ALICE_DEBT * B:
        assert after < before
        harms += 1
edge = F(ALICE_DEBT) * B * 1000 / ALICE_ETH
assert edge == 1_260_00
print(f"liquidation raises health above {int(edge) // 100}, lowers it below: {helps} and {harms} prices")
print(f"that is a fall of {float(1 - edge / trigger_price(ALICE_ETH, ALICE_DEBT)) * 100:.0f} percent after the trigger")

# the price jumps straight to 1100: all the collateral cannot cover the debt
GAP = 1_100_00
worth = value(ALICE_ETH, GAP)
cover = worth / B
lost = ALICE_DEBT - cover
assert worth < ALICE_DEBT
print(f"at {GAP // 100}: collateral {int(worth) // 100}, debt {ALICE_DEBT // 100}, a bot repays at most {float(cover) / 100:.0f}, left unpaid {float(lost) / 100:.0f}")

"""Alice's loan: health along a falling price, and the price the contract reads."""
from _market import *

print(f"alice locks {ALICE_ETH // 1000} ether at {START_PRICE // 100}, borrows {ALICE_DEBT // 100}, threshold {THRESHOLD_BP // 100}")
for p in (2000, 1800, 1600, 1520, 1500, 1450):
    h = health(ALICE_ETH, ALICE_DEBT, p * 100)
    print(f"price {p} value {int(value(ALICE_ETH, p * 100)) // 100} health {float(h):.2f}")
t = trigger_price(ALICE_ETH, ALICE_DEBT)
assert t == 1_500_00 and health(ALICE_ETH, ALICE_DEBT, int(t)) == 1
print(f"trigger price {int(t) // 100}")
assert int(value(ALICE_ETH, START_PRICE)) == 20_000_00
assert f"{float(health(ALICE_ETH, ALICE_DEBT, START_PRICE)):.2f}" == "1.33"

# no liquidation while health is at or above one, including exactly one
refused = 0
for p in range(1500, 2001):
    try:
        liquidate(ALICE_ETH, ALICE_DEBT, p * 100, ALICE_DEBT // 2)
        raise AssertionError(f"liquidated at {p}")
    except Reverted:
        refused += 1
assert refused == 501
liquidate(ALICE_ETH, ALICE_DEBT, 1_499_99, ALICE_DEBT // 2)   # one cent under: allowed
print(f"refused at every price from 1500 to 2000: {refused}")

# the exchanges already say 1450, but the contract still reads 1520
MARKET, ORACLE = 1_450_00, 1_520_00
assert health(ALICE_ETH, ALICE_DEBT, MARKET) < 1 < health(ALICE_ETH, ALICE_DEBT, ORACLE)
try:
    liquidate(ALICE_ETH, ALICE_DEBT, ORACLE, ALICE_DEBT // 2)
    raise AssertionError("sent early and it worked")
except Reverted as e:
    print(f"exchanges {MARKET // 100} contract reads {ORACLE // 100} health {float(health(ALICE_ETH, ALICE_DEBT, ORACLE)):.2f}: reverts, {e}")

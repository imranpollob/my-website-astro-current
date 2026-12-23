"""One transaction: borrow, repay half of Alice's debt, take her ether, sell it, pay the flash loan back."""
from _market import *


def run(sell_cost_bp):
    cash = 0
    repay = ALICE_DEBT * CLOSE_BP // 10_000
    cash += repay                                                     # flash loan arrives
    cash -= repay                                                     # repay part of Alice's debt
    eth_left, debt_left, seized = liquidate(ALICE_ETH, ALICE_DEBT, DROP_PRICE, repay)
    got = value(seized, DROP_PRICE) * (10_000 - sell_cost_bp) / 10_000
    cash += got                                                       # sell the ether
    owed = repay * (10_000 + FLASH_FEE_BP) // 10_000
    if cash < owed:
        raise Reverted("cannot repay the flash loan")
    cash -= owed
    return dict(repay=repay, seized=seized, worth=value(seized, DROP_PRICE), got=got, owed=owed, keep=cash,
                eth_left=eth_left, debt_left=debt_left)


x = run(SWAP_COST_BP)
assert x["repay"] == 6_000_00 and x["worth"] == 6_300_00 and x["owed"] == 6_003_00
assert x["keep"] == x["got"] - x["owed"]
print(f"borrow {x['repay'] // 100} seized ether {float(x['seized']) / 1000:.3f} worth {int(x['worth']) // 100}")
print(f"sold for {float(x['got']) / 100:.2f} paid back {x['owed'] // 100} fee {(x['owed'] - x['repay']) // 100}")
print(f"left in the contract {float(x['keep']) / 100:.2f} gas {GAS // 100} profit {float(x['keep'] - GAS) / 100:.2f}")
assert x["keep"] - GAS == 248_10
h = health(x["eth_left"], x["debt_left"], DROP_PRICE)
assert health(ALICE_ETH, ALICE_DEBT, DROP_PRICE) < 1 < h
print(f"health before {float(health(ALICE_ETH, ALICE_DEBT, DROP_PRICE)):.2f} after {float(h):.2f}")
print(f"alice has ether {float(x['eth_left']) / 1000:.3f} debt {x['debt_left'] // 100}")

# a bad sale: the whole transaction reverts, so no debt was repaid and no ether moved
try:
    run(600)
    raise AssertionError("should have reverted")
except Reverted as e:
    print(f"sale loses 6 percent: reverts, {e}")

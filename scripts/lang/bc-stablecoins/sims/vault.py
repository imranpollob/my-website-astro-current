"""A toy crypto-backed vault: lock ether, borrow coins, get liquidated when the price falls.

Follows the shape in the Sky liquidation docs: below the ratio the whole debt goes to auction, the
auction must raise the debt plus a penalty, and leftover collateral returns to the owner. The ratio,
penalty and prices are toy values (the Federal Reserve note of February 2024 uses 150 dollars of
ether per 100 coins as its example). A real auction starts above the market and steps down; here the
buyers simply pay the current price.
"""
from fractions import Fraction

LOCKED = 4            # ether
DEBT = 200            # coins borrowed, one dollar each
RULE = 150            # collateral must be worth at least this percent of the debt
PENALTY = 10          # coins
PRICES = [100, 90, 80, 70]


def ratio(ether, price, debt):
    return Fraction(ether * price * 100, debt)


print(f"rule {RULE}")
fired = None
for p in PRICES:
    r = ratio(LOCKED, p, DEBT)
    assert r.denominator == 1
    safe = r >= RULE
    print(f"step price {p} worth {LOCKED * p} ratio {r} {'safe' if safe else 'liquidate'}")
    if not safe:
        fired = p
        break
assert fired == 70 and ratio(LOCKED, 80, DEBT) == 160 and ratio(LOCKED, fired, DEBT) == 140
assert all(ratio(LOCKED, p, DEBT) != RULE for p in PRICES)

target = DEBT + PENALTY
sold = Fraction(target, fired)
assert sold == 3 and sold.denominator == 1
left = LOCKED - sold
print(f"auction target {target} debt {DEBT} penalty {PENALTY} sold {sold} returned {left}")

# Alice keeps the coins she borrowed and gets the leftover ether: she is worse off by the penalty.
alice = DEBT + left * fired
hold = LOCKED * fired
assert hold - alice == PENALTY
print(f"alice coins {DEBT} ether {left} worth {alice} instead_of {hold}")

# A crash that jumps past the line: the collateral is worth less than the debt.
crash = 45
worth = LOCKED * crash
short = DEBT - worth
assert short == 20 and ratio(LOCKED, crash, DEBT) == 90
print(f"crash price {crash} worth {worth} debt {DEBT} short {short}")

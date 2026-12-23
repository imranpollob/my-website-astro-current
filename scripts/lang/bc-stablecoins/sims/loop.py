"""A toy mint and burn loop, to show dilution. It is not a model of Terra.

Redeeming 100 coins burns them and mints 100 dollars worth of a sister token at the current market
price; the seller sells the new tokens into a pool that keeps (tokens x cash) fixed.
"""
from fractions import Fraction

tokens, cash = Fraction(100), Fraction(400)      # the sister token starts at 4 dollars
k = tokens * cash
price = cash / tokens
assert price == 4
REDEEM = 100                             # coins burned per round
print(f"redeem {REDEEM}")
last_minted, last_got = 0, 101
for n in range(1, 5):
    minted = Fraction(REDEEM) / price
    tokens += minted
    got = cash - k / tokens
    cash = k / tokens
    new_price = cash / tokens
    assert minted > last_minted and got < last_got and got < REDEEM and new_price < price
    print(f"round {n} price {float(price):.2f} minted {float(minted):.0f} got {float(got):.0f} after {float(new_price):.2f}")
    last_minted, last_got, price = minted, got, new_price
assert round(float(last_minted)) == 134 and round(float(price), 2) == 0.30

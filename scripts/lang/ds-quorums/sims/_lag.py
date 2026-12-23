"""The toy model behind cards 11 to 13: three nodes that lag, and the heights the walks draw.

Each node is 0, 1, 2 or 3 blocks behind the head with the chances in LAG, and the three lag
independently. All cases are enumerated, so there is no sampling error.
"""
from fractions import Fraction

LAG = {0: Fraction(1, 2), 1: Fraction(1, 4), 2: Fraction(3, 20), 3: Fraction(1, 10)}
DEPTH = 1                        # in the rates, the payment is one block below the head
BUG = Fraction(1, 20)            # share of N3's balance answers that are wrong

PAYMENT_BLOCK = 1000             # the block the receipt names in the two walks
CREDIT_HEIGHTS = (1000, 1000, 999)   # card 11: N3 is one block behind
WAIT_HEIGHTS = (1000, 999, 999)      # card 12: N2 and N3 are behind


def chance(lags):
    p = Fraction(1)
    for x in lags:
        p *= LAG[x]
    return p


def answers(heights, block):
    """What each node says for the receipt: (its height, the block it names or None)."""
    return [(h, block if h >= block else None) for h in heights]


def per100(x):
    return round(float(x) * 100)

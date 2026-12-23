"""Asking three nodes for a receipt: trusting one, a plain vote, and the height rule on the cards."""
from fractions import Fraction
from itertools import product

from _lag import (CREDIT_HEIGHTS, DEPTH, LAG, PAYMENT_BLOCK, WAIT_HEIGHTS, answers, chance, per100)


def plain_vote(replies):
    """Two of three wins, and a missing receipt counts as a vote for "not found"."""
    seen = sum(1 for _, block in replies if block is not None)
    return "credit" if seen >= 2 else "not found"


def height_rule(replies):
    """A node's silence counts only if it has reached the block that a receipt names."""
    named = [block for _, block in replies if block is not None]
    if not named:
        return "wait"                    # no receipt names a block, so no node can say no
    block = named[0]
    yes = sum(1 for _, b in replies if b == block)
    no = sum(1 for h, b in replies if b is None and h >= block)
    return "credit" if yes >= 2 else "not found" if no >= 2 else "wait"


# The two walks on the cards.
assert plain_vote(answers(CREDIT_HEIGHTS, PAYMENT_BLOCK)) == "credit"
assert height_rule(answers(CREDIT_HEIGHTS, PAYMENT_BLOCK)) == "credit"
assert plain_vote(answers(WAIT_HEIGHTS, PAYMENT_BLOCK)) == "not found"
assert height_rule(answers(WAIT_HEIGHTS, PAYMENT_BLOCK)) == "wait"
# All three behind: nobody shows a receipt.
assert height_rule(answers((999, 999, 999), PAYMENT_BLOCK)) == "wait"
# Two nodes past the block with no receipt would be a real "no".
assert height_rule([(1000, 1000), (1000, None), (1000, None)]) == "not found"

# The rates. The payment really is on the chain, so every "not found" is wrong.
HEAD = 1000
one_wrong = Fraction(0)
plain = {"credit": Fraction(0), "not found": Fraction(0)}
rule = {"credit": Fraction(0), "not found": Fraction(0), "wait": Fraction(0)}
for lags in product(LAG, repeat=3):
    p = chance(lags)
    replies = answers([HEAD - x for x in lags], HEAD - DEPTH)
    one_wrong += p * Fraction(sum(1 for _, b in replies if b is None), 3)
    plain[plain_vote(replies)] += p
    rule[height_rule(replies)] += p

assert sum(LAG.values()) == 1 and sum(plain.values()) == 1 and sum(rule.values()) == 1
assert rule["not found"] == 0 and 0 < plain["not found"] < one_wrong
assert plain["not found"] == rule["wait"]   # the same cases: a false "no" turns into "wait"

print("trust one node: false not-found per 100:", per100(one_wrong))
print("plain two of three: false not-found per 100:", per100(plain["not found"]))
print("height rule: false not-found per 100:", per100(rule["not found"]))
print("height rule: wait and ask again per 100:", per100(rule["wait"]))

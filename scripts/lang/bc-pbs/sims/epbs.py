"""When the proposer is paid under EIP-7732 (the proposal's 60 percent same-slot vote threshold)."""
from fractions import Fraction

from _pbs import auction

THRESHOLD = Fraction(6, 10)     # BUILDER_PAYMENT_THRESHOLD in the EIP
_, _, bid = auction()


def paid(revealed_and_included, share_of_stake_voting_for_block):
    return bid if revealed_and_included or share_of_stake_voting_for_block >= THRESHOLD else 0


assert paid(True, Fraction(9, 10)) == bid
assert paid(False, Fraction(9, 10)) == bid, "builder stays silent, block was timely: still paid"
assert paid(False, Fraction(1, 10)) == 0, "a late block that drew few votes does not charge the builder"

print(f"revealed: proposer paid {paid(True, Fraction(9, 10))}")
print(f"silent builder, timely block: proposer paid {paid(False, Fraction(9, 10))}")
print(f"silent builder, late block: proposer paid {paid(False, Fraction(1, 10))}")

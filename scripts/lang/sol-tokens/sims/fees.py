"""A toy Token-2022 token with a transfer fee: the rounding and the cap from the program source."""
from _tokens import UNIT

BPS = 100  # one percent, a made-up setting for the toy token
MAX_FEE = 5_000 * UNIT


def fee(amount, bps=BPS, maximum=MAX_FEE):
    """calculate_fee in the transfer fee extension: round up, then cap."""
    if bps == 0 or amount == 0:
        return 0
    return min(-(-amount * bps // 10_000), maximum)


sent = 100 * UNIT
withheld = fee(sent)
balance_change = sent - withheld
assert withheld == UNIT and balance_change == 99 * UNIT
assert fee(1) == 1  # rounds up
assert fee(10 ** 12) == MAX_FEE  # capped
print("sent", sent // UNIT, "withheld", withheld // UNIT, "balance change", balance_change // UNIT)

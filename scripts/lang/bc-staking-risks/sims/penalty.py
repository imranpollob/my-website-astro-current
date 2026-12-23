"""What a slashed 32 ETH validator loses: the first cut (electra slash_validator) and the correlation
penalty (electra process_slashings, integer for integer). The network size is a toy."""
from _spec import (GWEI, INCREMENT, MULTIPLIER, SLASH_QUOTIENT, SLASHINGS_VECTOR, days)

STAKE = 32 * GWEI
TOTAL = 1_000_000 * STAKE


def first_cut(effective: int) -> int:
    return effective // SLASH_QUOTIENT


def correlation(effective: int, total: int, slashed_sum: int) -> int:
    adjusted = min(slashed_sum * MULTIPLIER, total)
    per_increment = adjusted // (total // INCREMENT)
    return per_increment * (effective // INCREMENT)


first = first_cut(STAKE)
assert first == 7_812_500 and first / GWEI == 0.0078125

# name, ether slashed around the same time (the offender included)
CASES = [("alone", STAKE), ("1%", TOTAL // 100), ("10%", TOTAL // 10), ("34%", TOTAL * 34 // 100)]
second = {name: correlation(STAKE, TOTAL, s) for name, s in CASES}
assert 0 < second["alone"] < STAKE // 100_000
assert second["1%"] == STAKE * 3 // 100 and second["10%"] == STAKE * 3 // 10
assert second["34%"] == STAKE                                   # over a third together: everything
assert correlation(STAKE, TOTAL, TOTAL // 3 - STAKE) < STAKE    # just under a third: not quite
assert first + second["alone"] < STAKE // 1000                  # alone: under a tenth of one percent

mid, out = SLASHINGS_VECTOR // 2, SLASHINGS_VECTOR
assert 18 < days(mid) < 18.5 and 36 < days(out) < 37

print(f"first cut {first / GWEI:.7f} of 32")
for name, s in CASES:
    print(f"together {name}: second cut {second[name] / GWEI:.4f} of 32")
print(f"second cut at epoch {mid} = day {days(mid):.1f}")
print(f"can withdraw from epoch {out} = day {days(out):.1f}")

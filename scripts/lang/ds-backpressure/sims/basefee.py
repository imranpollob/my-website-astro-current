"""The base fee rule of EIP-1559, in whole numbers as the EIP writes it."""
DENOMINATOR, ELASTICITY = 8, 2


def next_fee(base, used, limit):
    target = limit // ELASTICITY
    if used == target:
        return base
    if used > target:
        delta = max(base * (used - target) // target // DENOMINATOR, 1)
        return base + delta
    delta = base * (target - used) // target // DENOMINATOR
    return base - delta


LIMIT = 60_000_000          # the gas limit in the ethereum.org example; only the ratio matters
UNIT = 10 ** 9
START = 100 * UNIT          # one hundred units
fee, fees = START, [START]
for _ in range(10):         # ten completely full blocks
    fee = next_fee(fee, LIMIT, LIMIT)
    fees.append(fee)
top = fee
for _ in range(10):         # then ten empty blocks
    fee = next_fee(fee, 0, LIMIT)
    fees.append(fee)

print(f"setup: 10 full blocks then 10 empty, largest change 1/{DENOMINATOR}")
for i, f in enumerate(fees):
    print(f"block {i:2d}: {f / UNIT:.1f}")
ups = [b / a - 1 for a, b in zip(fees[:10], fees[1:11])]
downs = [1 - b / a for a, b in zip(fees[10:-1], fees[11:])]
assert all(abs(u - 0.125) < 1e-6 and u <= 0.125 for u in ups)
assert all(abs(d - 0.125) < 1e-6 for d in downs)
assert next_fee(START, LIMIT // 2, LIMIT) == START          # half full: no change
print(f"ten full blocks: {top / UNIT:.0f}; ten empty blocks after: {fee / UNIT:.0f}")
assert round(top / UNIT) == 325 and round(fee / UNIT) == 85

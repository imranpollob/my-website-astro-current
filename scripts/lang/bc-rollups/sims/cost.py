"""Toy cost sharing: a batch pays one fixed cost, and each payment pays for its own data.

The units are illustrative. They are not real fees.
"""

FIXED = 100
PER_PAYMENT = 2
SIZES = (1, 10, 100, 1000)


def per_payment(n, data=PER_PAYMENT):
    return (FIXED + data * n) / n


print(f"fixed {FIXED} per_payment_data {PER_PAYMENT}")
costs = [per_payment(n) for n in SIZES]
for n, c in zip(SIZES, costs):
    print(f"batch {n} each {c:g} fixed_share {FIXED / n:g}")

assert costs == [102, 12, 3, 2.1]
assert all(a > b for a, b in zip(costs, costs[1:])), "bigger batches must be cheaper per payment"
assert all(per_payment(n) > PER_PAYMENT for n in (1, 10**3, 10**9)), "never below its own data"

# squeeze the data to half: the floor drops with it
half = per_payment(1000, PER_PAYMENT / 2)
print(f"squeezed data {PER_PAYMENT / 2:g} batch 1000 each {half:g}")
assert half == 1.1

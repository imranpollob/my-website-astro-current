"""The fee of one withdrawal (a transfer plus a memo) at different limits and prices."""
from _common import (ALICE, BASE_FEE, BURN_PERCENT, HOT, MAX_CU, budget_of, priority_fee, simulated,
                     total_fee, withdrawal, writable)

PRICE = 100_000                                   # made-up price, micro-lamports per unit

sim = simulated()
assert sim["err"] is None
used = sim["unitsConsumed"]
# The node's own fee for the simulated message (limit 1,400,000, price 10,000) matches the formula.
assert sim["fee"] == BASE_FEE + priority_fee(10_000, MAX_CU) == 19_000
sized = (used * 11 + 9) // 10                     # ten percent margin, rounded up
print("units used in simulation", used)
print("sized limit", sized)

loose, tight = withdrawal(price=PRICE), withdrawal(price=PRICE, limit=sized)
assert set(writable(tight)) == {HOT.pubkey(), ALICE}
default = budget_of(loose)[1]
assert default == 3_000 + 3_000 + 200_000 == 206_000
print("default limit", default)
print("price", PRICE)
for name, msg in (("default", loose), ("sized", tight)):
    price, limit = budget_of(msg)
    print(name, "limit", limit, "priority", priority_fee(price, limit), "total", total_fee(msg))
assert (priority_fee(PRICE, default), priority_fee(PRICE, sized)) == (20_600, 80)
assert total_fee(withdrawal()) == BASE_FEE                 # no price set: the base fee only
print("base only", total_fee(withdrawal()), "two signatures", 2 * BASE_FEE)
print("burned", BASE_FEE * BURN_PERCENT // 100, "to validator", BASE_FEE - BASE_FEE * BURN_PERCENT // 100)

# Rounding up: one micro-lamport per unit at 300,000 units is 0.3 lamport, charged as 1.
assert priority_fee(1, 300_000) == 1 and priority_fee(0, 300_000) == 0
print("round up", 300_000, "micro", "->", priority_fee(1, 300_000), "lamport")

# A limit under what it needs: the transaction fails, and the fee is still charged.
short = 700
assert short < used
# Both limits, simulated against mainnet: the sized one succeeds, the short one runs out of units.
ok, out = simulated("sized"), simulated("short")
assert ok["err"] is None and ok["unitsConsumed"] == used and sized == 797
assert out["err"] == {"InstructionError": [3, "ComputationalBudgetExceeded"]}       # the memo runs out
assert ok["fee"] == BASE_FEE + priority_fee(10_000, sized) and out["fee"] == BASE_FEE + priority_fee(10_000, short)
print("simulated at limit", sized, "ok; at limit", short, "ComputationalBudgetExceeded")
failed = total_fee(withdrawal(price=PRICE, limit=short))
assert failed == BASE_FEE + 70
print("short limit", short, "fails, fee still", failed)

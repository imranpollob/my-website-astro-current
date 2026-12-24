"""TOY model of one day of sponsorship: a flood of fake accounts against a few real new customers.

Gas costs come from the Foundry run (../cmd/facts.out). The deposit, the daily budget, the flood size and the
rule "one stamp per signed-in customer" are toy choices. A request is (customer, account). The backend decides
whether to stamp it; the EntryPoint refuses it if the deposit cannot cover the worst case.
"""
import random
from pathlib import Path

FACTS = dict(l.split() for l in (Path(__file__).parent.parent / "cmd" / "facts.out").read_text().split("\n") if l.strip())
WORST = int(FACTS["swap.worst_wei"])
REAL_COST = int(FACTS["swap.cost_wei"])
FAKE_COST = int(FACTS["fake.cost_wei"])
ETHER = 10**18
DEPOSIT = 1 * ETHER
BUDGET = ETHER // 5  # 0.2 ether a day
FAKES, REAL = 2000, 20

# Mallory signs in once, then makes an account per request. Each real customer makes one.
requests = [("mallory", f"fake{i}") for i in range(FAKES)] + [(f"user{i}", f"acct{i}") for i in range(REAL)]
random.Random(7).shuffle(requests)


def run(per_account=False, per_customer=False, budget=None):
    deposit, spent, stamps = DEPOSIT, 0, {"real": 0, "fake": 0}
    accounts, customers, empty_after = set(), set(), None
    for customer, account in requests:
        if per_account and account in accounts:
            continue
        if per_customer and customer in customers:
            continue
        if budget is not None and spent + WORST > budget:
            continue
        if deposit < WORST:  # AA31 paymaster deposit too low
            if empty_after is None:
                empty_after = stamps["fake"]
            continue
        accounts.add(account)
        customers.add(customer)
        cost = FAKE_COST if customer == "mallory" else REAL_COST
        deposit -= cost
        spent += cost
        stamps["fake" if customer == "mallory" else "real"] += 1
    return dict(spent=spent, left=deposit, real=stamps["real"], fake=stamps["fake"], empty_after=empty_after)


cases = {
    "none": run(),
    "account": run(per_account=True),
    "budget": run(budget=BUDGET),
    "customer": run(per_customer=True, budget=BUDGET),
}
none, account, budget, customer = (cases[k] for k in ("none", "account", "budget", "customer"))

# no limit: the deposit is used up and most real customers are turned away
assert none["left"] < WORST and none["real"] < REAL and none["empty_after"] > 100
# a cap per account changes nothing: every fake account is new
assert account == none
# a daily budget alone protects the money, not the customers
assert budget["spent"] <= BUDGET and budget["left"] >= DEPOSIT - BUDGET and budget["real"] < REAL
# one per signed-in customer, plus the budget: Mallory gets one, everyone real is served
assert customer["fake"] == 1 and customer["real"] == REAL and customer["spent"] <= BUDGET

print("flood.fakes", FAKES)
print("flood.real", REAL)
print("flood.deposit_wei", DEPOSIT)
print("flood.budget_wei", BUDGET)
for name, r in cases.items():
    for key in ("spent", "left", "real", "fake"):
        print(f"{name}.{key}", r[key])
print("none.empty_after_fakes", none["empty_after"])

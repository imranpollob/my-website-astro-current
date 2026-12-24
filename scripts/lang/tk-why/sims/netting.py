"""Toy model (labelled): cash needed to settle one day of trades, one at a time versus netted. Millions.

Instant (one at a time) settlement: each payer must hold the cash when its trade settles.
Netting: the day's payments are added up and only the difference moves, once.
"""

trades = [("A", "B", 100), ("B", "A", 90), ("A", "B", 40), ("B", "A", 30)]   # payer, payee, amount


def cash_needed_one_at_a_time(bank):
    """Smallest starting cash so that the bank never goes below zero."""
    bal, worst = 0, 0
    for payer, payee, amt in trades:
        bal += amt if payee == bank else -amt if payer == bank else 0
        worst = max(worst, -bal)
    return worst


net_a = sum(-amt if p == "A" else amt for p, _, amt in trades)    # negative: A pays
gross_a, gross_b = cash_needed_one_at_a_time("A"), cash_needed_one_at_a_time("B")
netted_a, netted_b = max(0, -net_a), max(0, net_a)

assert (gross_a, gross_b) == (100, 0)
assert (netted_a, netted_b) == (20, 0)
assert sum(a for *_, a in trades) == 260

print("trades", " ".join(f"{p}>{q}:{a}" for p, q, a in trades))
print(f"one at a time: A needs {gross_a}, B needs {gross_b}")
print(f"netted: A needs {netted_a}, B needs {netted_b}")

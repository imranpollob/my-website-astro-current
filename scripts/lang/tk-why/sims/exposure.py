"""Toy model (labelled): a buyer's exposure while a bond trade waits to settle.

Money is in millions. Trade agreed Monday at 09:00 at a price of 100; settlement is two business days
later (Wednesday), as in markets that still take two days. The price walks hourly (seeded).

Two different risks (BIS 2023 Box D):
  replacement cost: the seller fails before settlement, so the buyer must buy again at today's price.
  principal: one leg moves and the other does not (only when the two legs settle separately).
"""
import random

PRICE = 100.0
HOURS = 48                      # two business days of trading-hour steps, toy
# Seed picked so the walk ends higher than it started (the case that hurts the buyer); prices can also fall.
rng = random.Random(47)

path = [PRICE]
for _ in range(HOURS):
    path.append(round(path[-1] + rng.choice([-0.5, -0.25, 0.25, 0.5]), 2))

replacement = [round(max(0.0, p - PRICE), 2) for p in path]
peak = max(replacement)
peak_hour = replacement.index(peak)
assert replacement[0] == 0 and peak > 0
assert path[-1] == 102.0 and replacement[-1] == 2.0   # the card: bonds that cost 100 now cost 102
assert all(r < PRICE for r in replacement)     # never the whole amount

# Split legs: on the settlement day the buyer sends cash at 10:00, the bonds are due at 15:00.
CASH_SENT, BONDS_DUE = 10, 15
split = [PRICE if CASH_SENT <= h < BONDS_DUE else 0 for h in range(24)]
assert max(split) == PRICE and sum(1 for x in split if x) == BONDS_DUE - CASH_SENT



class SellerFails(Exception):
    pass


def buyer_loss(atomic, fail_after):
    """Settle cash leg then bond leg; the seller fails after `fail_after` legs. What has the buyer lost?

    Atomic: both legs are one transaction, so an unfinished one is rolled back.
    """
    book = {"buyer_cash": PRICE, "seller_cash": 0.0, "buyer_bonds": 0, "seller_bonds": 1}
    before = dict(book)

    def cash():
        book["buyer_cash"] -= PRICE
        book["seller_cash"] += PRICE

    def bonds():
        book["seller_bonds"] -= 1
        book["buyer_bonds"] += 1

    try:
        for done, leg in enumerate((cash, bonds)):
            if done == fail_after:
                raise SellerFails
            leg()
    except SellerFails:
        if atomic:
            book = dict(before)
    paid = before["buyer_cash"] - book["buyer_cash"]
    return paid if book["buyer_bonds"] == 0 else 0.0


split_loss = [buyer_loss(False, k) for k in (0, 1, 2)]     # fail before, between, after the legs
atomic_loss = [buyer_loss(True, k) for k in (0, 1, 2)]
assert split_loss == [0.0, PRICE, 0.0]                     # only the gap between the legs hurts
assert atomic_loss == [0.0, 0.0, 0.0]

print("price", PRICE)
print("path", " ".join(f"{p:g}" for p in path))
print(f"peak replacement cost {peak:g} at hour {peak_hour}")
print(f"end price {path[-1]:g} replacement cost at settlement {replacement[-1]:g}")
print(f"split cash sent {CASH_SENT} bonds due {BONDS_DUE} principal at risk {max(split):g} hours {BONDS_DUE - CASH_SENT}")
print("split buyer loss by failure point " + " ".join(f"{x:g}" for x in split_loss))
print(f"atomic principal at risk {max(atomic_loss):g}")

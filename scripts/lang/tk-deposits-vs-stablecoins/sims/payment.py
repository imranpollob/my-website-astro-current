"""Cross-bank payment in both designs; every sheet balances at every step."""
from _books import (BIG, PAY, add, buy_coins, check, coin_pay, customer_deposits, deposit_pay, equities, equity,
                    redeem, same_bank_pay, side, start, uninsured)

w0 = start()
eq = equities(w0)
check(w0, eq)


def show(label, w):
    a, b = w["A"], w["B"]
    print(f"{label}: A cbm {a['owns']['cbm']} loans {a['owns']['loans']} alice {a['owes']['alice']}"
          f" | B cbm {b['owns']['cbm']} loans {b['owns']['loans']} bob {b['owes']['bob']}"
          f" | issuer reserve {side(w['I'], 'owns')} coins {side(w['I'], 'owes')}"
          f" | holds alice {w['coins'].get('alice', 0)} bob {w['coins'].get('bob', 0)}")


print(f"pay {PAY}")
print(f"equity A {eq['A']} B {eq['B']}")
show("start", w0)

# 1 tokenized deposit, two banks: burn, issue, settle
d = deposit_pay(w0)
check(d, eq)
show("deposit paid", d)
assert d["A"]["owes"]["alice"] == 100 - PAY and d["B"]["owes"]["bob"] == 10 + PAY
assert d["A"]["owns"]["cbm"] == 50 - PAY and d["B"]["owns"]["cbm"] == 50 + PAY
assert customer_deposits(d) == customer_deposits(w0)          # deposits moved, none created
assert d["A"]["owns"]["loans"] == 150                          # no loan was touched

# 2 the trap: issue at B without settling
bad = deposit_pay(w0, settled=False)
check(bad, eq)
assert bad["B"]["owns"]["cbm"] == w0["B"]["owns"]["cbm"] and bad["B"]["owns"]["claim_on_A"] == PAY
print(f"unsettled: B owes bob {bad['B']['owes']['bob']}, B new cbm 0, B is owed {bad['B']['owns']['claim_on_A']} by A")

# 3 same bank: only the names change
s = same_bank_pay(w0)
check(s, eq)
assert s["C"] == w0["C"] and s["B"] == w0["B"] and s["A"]["owns"] == w0["A"]["owns"]
assert side(s["A"], "owes") == side(w0["A"], "owes")
print("same bank: central bank unchanged")

# 4 stablecoin: buy, pay, redeem
c0 = buy_coins(w0)
check(c0, eq)
show("coins bought", c0)
assert c0["I"]["owns"]["deposit_at_A"] == side(c0["I"], "owes") == 100
c1 = coin_pay(c0)
check(c1, eq)
show("coin paid", c1)
for k in "ABCI":
    assert c1[k] == c0[k], k                                   # not one book changed
assert c1["coins"] == {"alice": 100 - PAY, "bob": PAY}
c2 = redeem(c1)
check(c2, eq)
show("redeemed", c2)
assert c2["B"] == d["B"] and c2["C"] == d["C"]                 # Bob ends where the deposit payment left him
assert c2["coins"]["bob"] == 0 and side(c2["I"], "owes") == 60

# 5 a company balance against the standard insurance amount (thousands)
assert uninsured(BIG) == 750 and uninsured(100) == 0
print(f"balance {BIG} above the limit {uninsured(BIG)}")

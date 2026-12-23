"""A toy fiat-backed coin: mint, redeem, the arbitrage that holds the price, and a blocked address.

The one for one rule and the blocked addresses follow Circle's USDC terms; the arbitrage follows the
Federal Reserve note of December 2022. All amounts are toy values. Money is in cents.
"""

DOLLAR = 100


class Issuer:
    def __init__(self):
        self.coins, self.reserve, self.blocked = {}, 0, set()

    def supply(self):
        return sum(self.coins.values())

    def check(self):
        assert self.reserve == self.supply() * DOLLAR, "every coin has a dollar behind it"

    def mint(self, who, dollars):
        self.reserve += dollars * DOLLAR
        self.coins[who] = self.coins.get(who, 0) + dollars
        self.check()

    def redeem(self, who, n):
        assert self.coins.get(who, 0) >= n and who not in self.blocked
        self.coins[who] -= n
        self.reserve -= n * DOLLAR
        self.check()
        return n * DOLLAR

    def send(self, frm, to, n):
        if frm in self.blocked or to in self.blocked:
            return False
        assert self.coins.get(frm, 0) >= n
        self.coins[frm] -= n
        self.coins[to] = self.coins.get(to, 0) + n
        self.check()
        return True


start = Issuer()
start.mint("others", 1000)
before = start.supply()
start.mint("Alice", 100)
print(f"mint dollars 100 coins {start.coins['Alice']} supply {before} to {start.supply()}")
got = start.redeem("Alice", 100)
assert got == 100 * DOLLAR and start.supply() == before
print(f"redeem coins 100 dollars {got // DOLLAR} supply {before + 100} to {start.supply()}")

# Below one dollar: buy on the market, redeem with the issuer.
cheap = 98
s = Issuer()
s.mint("others", 1000)
s.send("others", "Bob", 100)          # Bob buys 100 coins on the market
paid = 100 * cheap
back = s.redeem("Bob", 100)
assert back - paid == 2 * DOLLAR and s.supply() == 900
print(f"cheap price {cheap} paid {paid // DOLLAR} got {back // DOLLAR} profit {(back - paid) // DOLLAR} supply 1000 to {s.supply()}")

# Above one dollar: deposit with the issuer, sell on the market.
dear = 102
s = Issuer()
s.mint("others", 1000)
paid = 100 * DOLLAR
s.mint("Bob", 100)
s.send("Bob", "others", 100)          # Bob sells the new coins on the market
back = 100 * dear
assert back - paid == 2 * DOLLAR and s.supply() == 1100
print(f"dear price {dear} paid {paid // DOLLAR} got {back // DOLLAR} profit {(back - paid) // DOLLAR} supply 1000 to {s.supply()}")

# The issuer can block an address: its coins stop moving.
s = Issuer()
s.mint("Alice", 50)
s.mint("Mallory", 50)
s.blocked.add("Mallory")
assert not s.send("Mallory", "Alice", 1) and s.coins["Mallory"] == 50
assert s.send("Alice", "Bob", 1)
print("blocked Mallory send refused Alice send ok")

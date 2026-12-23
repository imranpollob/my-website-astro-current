"""Bitcoin's version: a retry that spends the same coin is refused; one with other coins pays again."""
from _toy import Coins

c = Coins({"coin A": 1, "coin B": 1})
assert c.spend(["coin A"], 1) == "accepted"
assert c.spend(["coin A"], 1) == "rejected"
assert c.bob == 1
print("retry with the same coin: rejected, Bob has", c.bob)

c = Coins({"coin A": 1, "coin B": 1})
assert c.spend(["coin A"], 1) == "accepted"
assert c.spend(["coin B"], 1) == "accepted"
assert c.bob == 2
print("retry with another coin: accepted, Bob has", c.bob)

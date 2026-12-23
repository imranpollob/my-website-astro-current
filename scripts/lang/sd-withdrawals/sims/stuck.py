"""Nonce five signed with a low fee cap, the base fee jumps, six and seven wait behind it."""
from _chain import Chain, Tx

BASE_THEN, BASE_NOW = 10, 16
OLD = Tx(5, "w5", 30, 12, 1)
SIX = Tx(6, "w6", 10, 25, 2)
SEVEN = Tx(7, "w7", 20, 25, 2)
NEW = Tx(5, "w5", 30, 25, 2)

assert OLD.max_fee >= BASE_THEN and OLD.max_fee < BASE_NOW < SIX.max_fee
c = Chain(5)
for t in (OLD, SIX, SEVEN):
    assert c.submit(t) == "ok"
for _ in range(3):
    assert c.mine(BASE_NOW) == []               # nothing moves, though six and seven pay enough
print(f"base fee {BASE_THEN} then {BASE_NOW}")
print(f"old 5 max {OLD.max_fee} tip {OLD.tip}")
print(f"six seven max {SIX.max_fee} tip {SIX.tip}")
print(f"blocks waited 3, included {len(c.included)}")

small = Tx(5, "w5", 30, 13, 1)                  # less than a tenth more on either fee
assert c.submit(small) == "replacement underpriced"
print(f"replacement max {small.max_fee} tip {small.tip}: underpriced")
assert c.submit(NEW) == "ok"
took = c.mine(BASE_NOW)
assert [t.nonce for t in took] == [5, 6, 7] and c.paid("w5") == 30
assert c.submit(OLD) == "nonce too low"         # the old one can never run now
print(f"new 5 max {NEW.max_fee} tip {NEW.tip}: ok, next block takes {' '.join(str(t.nonce) for t in took)}")

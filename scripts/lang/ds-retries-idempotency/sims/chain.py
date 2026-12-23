"""The withdrawal sender: a fresh nonce on retry pays twice, the same bytes pay once."""
from _toy import Chain, withdrawals

# the story: the exchange uses nonce 7 to send Bob one ether, and the reply is lost
c = Chain(7)
assert c.send((7, 1)) == "accepted"
assert c.send((8, 1)) == "accepted"  # retry built with the next nonce
c.mine()
assert c.bob == 2
print("story nonces", 7, 8, "amount", 1)
print("fresh nonce on retry, Bob gets", c.bob)

c = Chain(7)
assert c.send((7, 1)) == "accepted"
waiting = c.send((7, 1))
c.mine()
mined = c.send((7, 1))
c.mine()
assert waiting == "already known" and mined == "nonce too low" and c.bob == 1
print("same bytes while waiting:", waiting)
print("same bytes after mined:", mined)
print("same bytes on retry, Bob gets", c.bob)

c = Chain(7)
answers = [c.send((7, 1)) for _ in range(10)]
c.mine()
assert answers == ["accepted"] + ["already known"] * 9 and c.bob == 1
print("ten copies, Bob gets", c.bob)

COUNT, LOSS = 1000, 0.1
fresh, lost_f = withdrawals(COUNT, LOSS, False, 7)
same, lost_s = withdrawals(COUNT, LOSS, True, 7)
assert fresh == COUNT + lost_f and fresh > COUNT
assert same == COUNT and lost_s > 0
for seed in range(200):
    assert withdrawals(300, 0.3, True, seed)[0] == 300
    n, lost = withdrawals(300, 0.3, False, seed)
    assert n == 300 + lost and n > 300
print("withdrawals", COUNT, "replies lost 1 in", round(1 / LOSS))
print("fresh nonce paid", fresh, "lost", lost_f)
print("same bytes paid", same, "lost", lost_s)

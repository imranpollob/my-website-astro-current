"""Mallory's double spend: the same coins paid to the exchange, then back to Mallory on a hidden branch."""
from _chain import Block, Exchange, Tx, branch
from _facts import TOY_CONFIRMATIONS as N

start = Block(None, 5, [], "one")
to_exchange = Tx("Mallory", "deposit-9", 5, "coin-m")
to_self = Tx("Mallory", "mallory", 5, "coin-m")           # spends the same coin
assert to_exchange.coin == to_self.coin and to_exchange.id != to_self.id
public = branch(start, [[to_exchange]], "one")            # block 6
secret = branch(start, [[to_self], []], "mallory")        # blocks 6 and 7, longer, shown later


def run(need):
    ex = Exchange(start, "deposit-9", need)
    ex.add(public[0])
    paid_out = ex.balance()                               # Mallory takes out whatever was credited
    ex.follow(secret)
    assert ex.rows[to_exchange.id]["state"] in ("removed", "reversed")
    assert ex.balance() == 0
    return paid_out


assert run(1) == 5            # credit at one confirmation: the exchange loses exactly five coins
assert run(N) == 0            # wait for three: nothing was ever withdrawable
assert all(to_exchange not in b.txs for b in secret)      # the payment cannot come back
print(f"loss at one confirmation {run(1)}")
print(f"loss at {N} confirmations {run(N)}")
print("public", public[0].height, public[0].hash)
for b in secret:
    print("secret", b.height, b.hash)

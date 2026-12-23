"""One withdrawal end to end through the final design: Alice has 100 coins and takes out 30."""
from _chain import Chain, Tx

balance, available = 100, 100
record = {"key": "w-81", "amount": 30, "state": "requested", "sent": []}
print(f"request key {record['key']} amount {record['amount']}")
print("gate passed")
available -= record["amount"]
record["state"] = "held"
print(f"held: balance {balance} available {available}")

c = Chain(8)
nonce = 8
first = Tx(nonce, "alice", 30, 20, 2)
record["sent"].append(first)                    # saved before sending
print(f"nonce {nonce}, saved hash A")
assert c.submit(first) == "ok"                  # the reply is lost
print("sent, reply lost")
assert c.submit(first) == "already known"
print("sent again: already known")
assert c.mine(24) == []
second = Tx(nonce, "alice", 30, 40, 4)          # fees jumped
record["sent"].append(second)
assert c.submit(second) == "ok"
print(f"replaced at nonce {nonce}: saved hash B")
assert c.mine(24) == [second]
c.mine(24)
c.mine(24)                                      # toy finality
assert c.paid("alice") == 30 and [t for _, t in c.included] == [second]
balance -= record["amount"]
record["state"] = "posted"
assert (balance, available) == (70, 70)
print(f"hash B final: posted, balance {balance} available {available}")

"""Alice's deposit meets a reorg of depth two, on a toy chain. The exchange waits for three confirmations."""
from _chain import Block, Exchange, Tx, branch
from _facts import TOY_CONFIRMATIONS as N

start = Block(None, 5, [], "one")
pay = Tx("Alice", "deposit-1", 5, "coin-a")
old = branch(start, [[pay], []], "one")                 # blocks 6 and 7
ex = Exchange(start, "deposit-1", N)
for b in old:
    ex.add(b)
assert ex.confirmations(pay.id) == 2 and ex.rows[pay.id]["state"] == "pending" and ex.balance() == 0

new = branch(start, [[], [], []], "two")                # a longer branch: blocks 6, 7, 8
removed = ex.follow(new)                                # blocks 7 and 6 come off
assert [b.height for b in removed] == [7, 6]            # depth two
assert len(new) > len(old)
assert ex.rows[pay.id]["state"] == "removed" and ex.balance() == 0
assert not any(k == "reversed credit" for k, *_ in ex.log)
later = branch(new[-1], [[pay], [], []], "two")         # Alice's payment is mined again, in block 9
ex.add(later[0])
assert ex.confirmations(pay.id) == 1 and ex.rows[pay.id]["state"] == "pending"
assert later[0].height == 9
ex.add(later[1])
assert ex.confirmations(pay.id) == 2 and ex.balance() == 0
ex.add(later[2])
assert ex.confirmations(pay.id) == N and ex.balance() == 5
assert len(ex.rows) == 1 and ex.rows[pay.id]["credited"] == 1      # one payment, one row, one credit
assert old[0].hash != later[0].hash                                  # keying by block would give two keys
assert len({(pay.id, old[0].hash), (pay.id, later[0].hash)}) == 2

# The boundary: a depth-two reorg cannot touch a deposit that already has three confirmations.
deep = Exchange(start, "deposit-1", N)
for b in branch(start, [[pay], [], []], "one"):
    deep.add(b)
assert deep.confirmations(pay.id) == 3 and deep.balance() == 5
base = deep.chain[1]
deep.follow(branch(base, [[], [], []], "two"))
assert deep.balance() == 5 and deep.rows[pay.id]["state"] == "credited"

print(f"need {N}")
print(f"pay {pay.id} amount {pay.amount}")
print(f"mined again in block {later[0].height}")
print("start", start.height, start.hash)
for b in old:
    print("old", b.height, b.hash)
for b in new + later:
    print("new", b.height, b.hash)

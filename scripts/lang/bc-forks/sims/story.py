"""The tie, the tie-break and the reorg, in two versions: an ordinary one and Mallory's double spend."""
from _chain import Block, Node, Tx

ab = Tx("Alice", "Bob", 2, "c1")
ca = Tx("Carol", "Alice", 1, "c2")
bc = Tx("Bob", "Carol", 3, "c3")

start = Block(None, [])
a = Block(start, [ab, ca])
b = Block(start, [ab, ca, bc])
a2 = Block(a, [])
assert a.height == b.height == 6 and a.hash != b.hash and a2.height == 7

node = Node(start)                   # a node on side B: it hears block B first
node.receive(b)
assert node.tip is b and node.confirmations(bc) == 1
node.receive(a)                      # same work: stay on B, keep A
assert node.tip is b
node.receive(a2)                     # more work on A: reorg
assert node.tip is a2
assert [(w, x.hash) for w, x in node.log[-3:]] == [("disconnect", b.hash), ("connect", a.hash), ("connect", a2.hash)]
assert [str(t) for t in node.mempool] == [str(bc)]      # two of the three are already in block A
assert node.confirmations(bc) == 0 and node.confirmations(ab) == 2
print(f"start height {start.height} hash {start.hash}")
print(f"A height {a.height} hash {a.hash}")
print(f"B height {b.height} hash {b.hash}")
print(f"A2 height {a2.height} hash {a2.hash}")
for name, block in (("A", a), ("B", b)):
    for t in block.txs:
        print(f"block {name} tx {t}")
print(f"back in mempool {node.mempool[0]}")

# Mallory spends the same coin twice: once to Bob, once back to Mallory.
to_bob = Tx("Mallory", "Bob", 5, "m1")
to_self = Tx("Mallory", "Mallory", 5, "m1")
a = Block(start, [to_self])
b = Block(start, [to_bob])
a2 = Block(a, [])
node = Node(start)
node.receive(b)
assert node.confirmations(to_bob) == 1
node.receive(a)
node.receive(a2)
assert node.tip is a2 and node.confirmations(to_bob) == 0
assert node.mempool == [] and [str(t) for t in node.dropped] == [str(to_bob)]   # it cannot come back
print(f"double spend dropped {node.dropped[0]}")
print(f"double spend winner {to_self}")
print(f"double spend hashes A {a.hash} B {b.hash} A2 {a2.hash}")

# Confirmations: the block holding the payment is the first one, each block on top adds one.
node = Node(start)
tip = Block(start, [ab])
node.receive(tip)
counts = [node.confirmations(ab)]
for _ in range(5):
    tip = Block(tip, [])
    node.receive(tip)
    counts.append(node.confirmations(ab))
assert counts == [1, 2, 3, 4, 5, 6]
print("confirmations " + " ".join(map(str, counts)))

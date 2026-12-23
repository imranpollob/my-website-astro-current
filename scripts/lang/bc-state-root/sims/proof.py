"""One account proof, a changed balance, and a fake state with a proof that fits its own root."""
from _trie import PATH, accounts, prove, read, record, short, trie, verify

real = trie(accounts())
proof = prove(real, PATH["Alice"])
assert len(proof) == 3 and [p[:1] for p in proof] == [b"B", b"B", b"L"]
value, bad = verify(real.hash(), PATH["Alice"], proof)
assert bad is None and read(value).balance == 5
print("proof nodes:", len(proof), "balance:", read(value).balance, "root:", short(real.hash()))

# The stranger changes only the balance in the leaf: that leaf no longer has the hash its parent names.
rest = proof[2][1:].split(b":", 1)[0]
lie = b"L" + rest + b":" + record(read(value)._replace(balance=9))
assert verify(real.hash(), PATH["Alice"], proof[:2] + [lie]) == (None, 2)
from _trie import H  # noqa: E402

print("leaf the parent names:", short(H(proof[2])), "edited leaf:", short(H(lie)), "-> rejected at node 3")

# A liar builds a whole state of their own: the proof fits its own root and not the header's.
fake = trie(accounts(Alice=accounts()["Alice"]._replace(balance=900)))
fproof = prove(fake, PATH["Alice"])
value, bad = verify(fake.hash(), PATH["Alice"], fproof)
assert bad is None and read(value).balance == 900
assert verify(real.hash(), PATH["Alice"], fproof) == (None, 0)
print("fake balance:", read(value).balance, "fake root:", short(fake.hash()), "header root:", short(real.hash()), "-> rejected at node 1")

"""Alice sends Bob 1 ether (the fee is left out): which node hashes change."""
from _trie import PATH, accounts, hashes, prove, short, trie, verify

before = accounts()
after = accounts(Alice=before["Alice"]._replace(balance=4, nonce=1), Bob=before["Bob"]._replace(balance=3))
assert sum(a.balance for a in before.values()) == sum(a.balance for a in after.values())
old, new = trie(before), trie(after)
ho, hn = hashes(old), hashes(new)
assert ho.keys() == hn.keys()
changed = [k for k in ho if ho[k] != hn[k]]
pair = "branch-" + PATH["Alice"][0]
assert sorted(changed) == sorted(["root", pair, "Alice", "Bob"])
for k in changed:
    print(f"{k}: {short(ho[k])} -> {short(hn[k])}")
print(f"changed: {len(changed)} of {len(ho)}, kept: {len(ho) - len(changed)}")

# The old root still answers for the old state; the old proof says nothing about the new one.
proof = prove(old, PATH["Alice"])
assert verify(old.hash(), PATH["Alice"], proof)[1] is None
assert verify(new.hash(), PATH["Alice"], proof) == (None, 0)
print("old proof: ok against the old root, rejected by the new root")

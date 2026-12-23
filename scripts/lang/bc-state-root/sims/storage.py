"""One storage write in the vault: storage root, then the vault's account, then the state root."""
from _trie import PATH, VAULT_SLOTS, accounts, hashes, short, slot_path, storage_trie, trie

before = accounts()
old_store = storage_trie(VAULT_SLOTS)
slots = dict(VAULT_SLOTS)
slots[1] = 4
new_store = storage_trie(slots)
after = accounts(Vault=before["Vault"]._replace(storage_root=new_store.hash()))
assert before["Vault"].storage_root == old_store.hash() != new_store.hash()
ho, hn = hashes(trie(before)), hashes(trie(after))
assert sorted(k for k in ho if ho[k] != hn[k]) == ["Vault", "root"]
assert len({slot_path(k) for k in VAULT_SLOTS}) == 3
for k, v in VAULT_SLOTS.items():
    print(f"slot {k}: {v}, path {slot_path(k)[:4]}...")
print("write: slot 1 from", VAULT_SLOTS[1], "to", slots[1])
print("storage root:", short(old_store.hash()), "->", short(new_store.hash()))
print("vault leaf:", short(ho["Vault"]), "->", short(hn["Vault"]))
print("state root:", short(ho["root"]), "->", short(hn["root"]))

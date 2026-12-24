"""Envelope encryption in a toy custody database: writing, reading, a stolen copy, a swapped key."""
import random

import _kms as K

kms = K.ToyKMS()
shares = K.make_shares()
db = K.build(kms, shares)

# every share has its own data key, and every row opens through the vault
data_keys = [kms.unwrap("signer", db[w]["key"], K.context(w)) for w in db]
assert len(set(data_keys)) == K.N_SHARES
assert K.opens(kms, db, shares) == K.N_SHARES
wrapped_len = {len(row["key"][1]) for row in db.values()}
assert wrapped_len == {60}
print(f"{K.N_SHARES} shares, {len(set(data_keys))} different data keys, all rows open")
print("locked data key:", wrapped_len.pop(), "bytes")

# the locked key stays the same size however big the thing it protects is
big = K.store(kms, 9999, bytes(1 << 20), random.Random(5))
assert len(big["key"][1]) == 60
print("1 MiB backup: its locked data key is", len(big["key"][1]), "bytes")

# a stolen copy of the database holds no share, no data key and no master key in the open
dump = b"".join(row["share"] + row["key"][1] for row in db.values())
assert not any(s in dump for s in shares.values())
assert not any(k in dump for k in data_keys)
assert not any(m in dump for m in kms._masters.values())
print("stolen copy: no share, data key or master key appears in it")

# the thief has no right to call the vault
before = len(kms.log)
try:
    K.read(kms, db[2], 2, caller="mallory")
    raise AssertionError("mallory was served")
except K.Denied:
    pass
assert kms.log[before:] == [("mallory", "unwrap", "wallet=2", False)]
print("mallory: refused, and the refusal is in the log")

# a broken-in signer is allowed, so the vault serves it; every call is logged
before = len(kms.log)
assert K.read(kms, db[2], 2) == shares[2]
assert kms.log[before:] == [("signer", "unwrap", "wallet=2", True)]
print("signer: served, and the call is in the log")

# the locked key is bound to its wallet: moved to another row, it does not open
moved = {"wallet": 2, "share": db[3]["share"], "key": db[3]["key"]}
try:
    K.read(kms, moved, 2)
    raise AssertionError("a moved key opened")
except K.Denied:
    print("wallet 3's locked key and share in wallet 2's row: the vault refuses")
# only the locked key moved: refused as well
try:
    K.read(kms, {"wallet": 2, "share": db[2]["share"], "key": db[3]["key"]}, 2)
    raise AssertionError("a moved key opened")
except K.Denied:
    print("only wallet 3's locked key in wallet 2's row: the vault refuses")
assert K.read(kms, db[3], 3) == shares[3]

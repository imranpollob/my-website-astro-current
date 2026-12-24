"""Changing the master key: direct encryption against envelope encryption, and the order of the steps."""
import random

import _kms as K

N = K.N_SHARES
shares = K.make_shares()

# Direct design: one master key locks every share itself
rng = random.Random(3)
old_master, new_master = rng.randbytes(32), rng.randbytes(32)
direct = {w: K.seal(old_master, s, K.context(w), rng) for w, s in shares.items()}
direct_new = {w: K.seal(new_master, K.open_(old_master, direct[w], K.context(w)), K.context(w), rng) for w in shares}
assert sum(direct[w] != direct_new[w] for w in shares) == N
assert all(K.open_(old_master, direct_new[w], K.context(w)) is None for w in shares)
print(f"direct: a new master key means {N} of {N} shares opened and locked again")

# Envelope design: rotate only adds a version
kms = K.ToyKMS()
db = K.build(kms, shares)
before = K.copy_db(db)
kms.rotate()
assert db == before and all(row["key"][0] == 1 for row in db.values())
assert K.opens(kms, db, shares) == N
print(f"rotate only: 0 of {N} rows changed, all still open under version 1")

# destroying the old version before rewrapping loses every row
early = K.ToyKMS()
early_db = K.build(early, shares)
early.rotate()
early.destroy(1)
assert K.opens(early, early_db, shares) == 0
print(f"destroy version 1 before rewrapping: 0 of {N} rows open")

# rewrap: only the locked keys change, the shares are not touched
K.rewrap_all(kms, db)
assert all(db[w]["share"] == before[w]["share"] for w in db)
assert all(db[w]["key"] != before[w]["key"] and db[w]["key"][0] == 2 for w in db)
assert all(len(db[w]["key"][1]) == len(before[w]["key"][1]) for w in db)
rewraps = sum(1 for c in kms.log if c[1] == "rewrap")
assert rewraps == N
print(f"rewrap: {rewraps} vault calls, {N} locked keys changed, 0 shares changed")
kms.destroy(1)
assert K.opens(kms, db, shares) == N
print(f"then destroy version 1: {K.opens(kms, db, shares)} of {N} rows open")

# bytes rewritten per item, direct against envelope
for name, size in (("32 byte share", 32), ("1 MiB backup", 1 << 20)):
    d = len(K.seal(new_master, bytes(size), b"x", rng))
    e = len(db[1]["key"][1])
    print(f"{name}: direct rewrites {d} bytes, envelope rewrites {e} bytes")
assert len(K.seal(new_master, bytes(32), b"x", rng)) == 60          # a tiny share saves nothing
assert len(K.seal(new_master, bytes(1 << 20), b"x", rng)) > 1_000_000

# scaled by arithmetic, not run: a million shares is a million rewrap calls
MILLION = 1_000_000
print(f"a million shares: {MILLION} rewrap calls, {MILLION * 60 // MILLION} bytes each")

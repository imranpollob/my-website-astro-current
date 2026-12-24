"""One open data key is copied from the signer's memory. What helps, and what does not."""
import random

import _kms as K

N = K.N_SHARES
shares = K.make_shares()
kms = K.ToyKMS()
db = K.build(kms, shares)
leaked = kms.unwrap("signer", db[2]["key"], K.context(2))
kept_copy = db[2]["share"]                       # the thief also copied the locked share


def opened_by(key, database):
    return [w for w, row in database.items() if K.open_(key, row["share"], K.context(w)) is not None]


assert opened_by(leaked, db) == [2]
print(f"leaked data key opens {len(opened_by(leaked, db))} of {N} rows")

kms.rotate()
K.rewrap_all(kms, db)
kms.destroy(1)
assert opened_by(leaked, db) == [2]
print(f"after rotate, rewrap and destroy: still opens {len(opened_by(leaked, db))} row")

# lock that one share again under a fresh data key
db[2] = K.store(kms, 2, K.read(kms, db[2], 2), random.Random(31))
assert opened_by(leaked, db) == [] and K.read(kms, db[2], 2) == shares[2]
print(f"share locked again under a new data key: opens {len(opened_by(leaked, db))} rows")
# but the copy taken earlier still opens: that share has to be treated as stolen
assert K.open_(leaked, kept_copy, K.context(2)) == shares[2]
print("the locked copy taken before still opens with the leaked key")

# if every share used one data key, one leak would open them all
rng = random.Random(41)
one_key = rng.randbytes(32)
shared = {w: {"share": K.seal(one_key, s, K.context(w), rng)} for w, s in shares.items()}
assert len(opened_by(one_key, shared)) == N
print(f"one data key for all shares: a leak opens {len(opened_by(one_key, shared))} of {N}")

# destroy every master key version and nothing opens
kms.destroy(2)
assert K.opens(kms, db, shares) == 0
print(f"every master key version destroyed: {K.opens(kms, db, shares)} of {N} rows open")

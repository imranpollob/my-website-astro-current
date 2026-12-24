"""A toy key management service and a toy custody vault, used by the sims and by figures.py.

This is a model, not a real service. The keys, shares and nonces come from a seeded generator, so the
output repeats. The cipher is pycryptodome's AES-GCM, checked against NIST vectors in kat.py.
A real system draws keys and nonces from a secure random source and keeps master keys in an HSM.
"""
import random

from Crypto.Cipher import AES

N_SHARES = 1000           # the toy custody database
SHARE_LEN = 32            # bytes in one toy key share
NONCE_LEN, TAG_LEN = 12, 16


class Denied(Exception):
    """The vault refused the call."""


def seal(key, plain, context, rng):
    nonce = rng.randbytes(NONCE_LEN)
    c = AES.new(key, AES.MODE_GCM, nonce=nonce, mac_len=TAG_LEN)
    c.update(context)
    cipher, tag = c.encrypt_and_digest(plain)
    return nonce + cipher + tag


def open_(key, blob, context):
    """Plaintext, or None when the tag check fails."""
    nonce, cipher, tag = blob[:NONCE_LEN], blob[NONCE_LEN:-TAG_LEN], blob[-TAG_LEN:]
    c = AES.new(key, AES.MODE_GCM, nonce=nonce, mac_len=TAG_LEN)
    c.update(context)
    try:
        return c.decrypt_and_verify(cipher, tag)
    except ValueError:
        return None


def context(wallet):
    """The non-secret label bound to a locked data key and to a locked share."""
    return f"wallet={wallet}".encode()


class ToyKMS:
    """Holds master key versions. No method ever returns a master key."""

    RIGHTS = {"signer": {"new", "unwrap"}, "rotator": {"rewrap"}, "admin": {"rotate", "destroy"}}

    def __init__(self, seed=7):
        self._rng = random.Random(seed)
        self._masters = {1: self._rng.randbytes(32)}
        self.current = 1
        self.log = []                      # (caller, call, context, allowed)

    def _check(self, caller, call, ctx=b""):
        ok = call in self.RIGHTS.get(caller, set())
        self.log.append((caller, call, ctx.decode(), ok))
        if not ok:
            raise Denied(f"{caller} may not {call}")

    def _wrap(self, data_key, ctx):
        return (self.current, seal(self._masters[self.current], data_key, ctx, self._rng))

    def _unwrap(self, wrapped, ctx):
        version, blob = wrapped
        if version not in self._masters:
            raise Denied("that key version is destroyed")
        key = open_(self._masters[version], blob, ctx)
        if key is None:
            raise Denied("tag check failed")
        return key

    def generate_data_key(self, caller, ctx):
        """A fresh data key, returned twice: open, and locked under the current master key."""
        self._check(caller, "new", ctx)
        data_key = self._rng.randbytes(32)
        return data_key, self._wrap(data_key, ctx)

    def unwrap(self, caller, wrapped, ctx):
        self._check(caller, "unwrap", ctx)
        return self._unwrap(wrapped, ctx)

    def rewrap(self, caller, wrapped, ctx):
        """Open under the old version and lock under the current one, inside the service."""
        self._check(caller, "rewrap", ctx)
        return self._wrap(self._unwrap(wrapped, ctx), ctx)

    def rotate(self, caller="admin"):
        self._check(caller, "rotate")
        self.current += 1
        self._masters[self.current] = self._rng.randbytes(32)

    def destroy(self, version, caller="admin"):
        self._check(caller, "destroy")
        del self._masters[version]


# ---------- the custody database ----------
def make_shares(n=N_SHARES, size=SHARE_LEN, seed=11):
    rng = random.Random(seed)
    return {w: rng.randbytes(size) for w in range(1, n + 1)}


def store(kms, wallet, share, rng):
    """The write walk: new data key, lock the share, keep only the locked forms."""
    data_key, wrapped = kms.generate_data_key("signer", context(wallet))
    row = {"wallet": wallet, "share": seal(data_key, share, context(wallet), rng), "key": wrapped}
    del data_key                          # a real service also wipes it from memory
    return row


def build(kms, shares, seed=23):
    rng = random.Random(seed)
    return {w: store(kms, w, s, rng) for w, s in shares.items()}


def read(kms, row, wanted, caller="signer"):
    """The read walk. The wallet number comes from the request, never from the row."""
    data_key = kms.unwrap(caller, row["key"], context(wanted))
    return open_(data_key, row["share"], context(wanted))


def rewrap_all(kms, db):
    for w, row in db.items():
        row["key"] = kms.rewrap("rotator", row["key"], context(w))


def copy_db(db):
    return {w: dict(row) for w, row in db.items()}


def opens(kms, db, shares):
    """How many rows the signer can still open correctly."""
    n = 0
    for w, row in db.items():
        try:
            n += read(kms, row, w) == shares[w]
        except Denied:
            pass
    return n

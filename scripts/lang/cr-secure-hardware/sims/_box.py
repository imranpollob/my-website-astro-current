"""Toy sealed boxes. A TOY: Python cannot really hide a key, and real attestation reports
carry certificate chains and many more fields. Hashes, signatures and encryption are
pycryptodome's. SHA-256, Ed25519 and AES-GCM are checked against published vectors in
kat.py; RSA-OAEP is checked only by the round trip in release.py.
"""
import random

from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA
from Crypto.Signature import eddsa

LIMIT = 10        # coins allowed in one request, checked inside the box
DAY_CAP = 100     # coins allowed in one day
ALICE_COINS = 3   # an honest request
MALLORY_COINS = 500
FIRST_COINS = 1   # the small first payment that hides the big one
NONCE_LEN = 16

# The programs a box can be started with. The bytes that are hashed are the bytes that run.
APPROVED = f"""LIMIT = {LIMIT}
def allows(payments):
    return sum(coins for _, coins in payments) <= LIMIT
"""
EDITED = f"""LIMIT = {LIMIT}
def allows(payments):
    return True
"""
BUGGY = f"""LIMIT = {LIMIT}
def allows(payments):
    return payments[0][1] <= LIMIT
"""


def seed_of(label):
    return SHA256.new(b"toy seed " + label).digest()


def key_from(label):
    return eddsa.import_private_key(seed_of(label))


def public(key):
    return key.public_key().export_key(format="raw")


def measure(code):
    return SHA256.new(code.encode()).digest()


def pack(payments):
    return ";".join(f"{to}:{coins}" for to, coins in payments).encode()


def check_signature(pub, message, signature):
    try:
        eddsa.new(eddsa.import_public_key(pub), "rfc8032").verify(message, signature)
        return True
    except ValueError:
        return False


class Box:
    """A signer that never hands its key out. With no program, it signs what it is asked."""

    def __init__(self, code=None):
        self._key = key_from(b"signer")
        self.public = public(self._key)
        self.code = code
        self._allows = None
        if code is not None:
            space = {}
            exec(code, space)
            self._allows = space["allows"]

    def export_key(self):
        raise PermissionError("key is marked non-extractable")

    def sign(self, payments):
        if self._allows is not None and not self._allows(payments):
            return None
        return eddsa.new(self._key, "rfc8032").sign(pack(payments))


# ---------- attestation ----------
HARDWARE = key_from(b"platform hardware")   # stands for the key the maker vouches for
MALLORY = key_from(b"mallory")


def report(code, nonce, box_public, signed_by=HARDWARE):
    body = measure(code) + nonce + box_public
    return body, eddsa.new(signed_by, "rfc8032").sign(body)


def verify(rep, expected_hash, nonce):
    """What a checker does with a report: signature, then program hash, then freshness."""
    body, sig = rep
    if not check_signature(public(HARDWARE), body, sig):
        return "not signed by the hardware"
    if body[:32] != expected_hash:
        return "wrong program"
    if body[32:32 + NONCE_LEN] != nonce:
        return "old report"
    return "trusted"


def box_public_of(rep):
    return rep[0][32 + NONCE_LEN:]


# ---------- key release ----------
def enclave_keypair(seed):
    r = random.Random(seed)
    return RSA.generate(2048, randfunc=r.randbytes)


class Vault:
    """Releases a data key only for an approved program, locked to the key in the report."""

    def __init__(self, data_key, approved_hash):
        self._data_key = data_key
        self.approved = approved_hash
        self._r = random.Random(11)

    def release(self, rep, nonce):
        verdict = verify(rep, self.approved, nonce)
        if verdict != "trusted":
            return None
        pub = RSA.import_key(box_public_of(rep))
        return PKCS1_OAEP.new(pub, hashAlgo=SHA256, randfunc=self._r.randbytes).encrypt(self._data_key)


def open_released(private, sealed):
    return PKCS1_OAEP.new(private, hashAlgo=SHA256).decrypt(sealed)


# ---------- a running total that survives restarts ----------
class CountingBox:
    """Keeps a daily total. It saves it on the server, encrypted and authenticated with a
    key only the box has. `counter` is a count the server cannot rewind (None: no check)."""

    def __init__(self, counter=None):
        self._seal = SHA256.new(b"toy sealing key").digest()
        self._r = random.Random(5)
        self.counter = counter
        self.total = 0
        self.version = 0

    def save(self):
        nonce = self._r.randbytes(12)
        c = AES.new(self._seal, AES.MODE_GCM, nonce=nonce)
        sealed, tag = c.encrypt_and_digest(f"{self.version} {self.total}".encode())
        return nonce + sealed + tag

    def load(self, blob):
        c = AES.new(self._seal, AES.MODE_GCM, nonce=blob[:12])
        version, total = map(int, c.decrypt_and_verify(blob[12:-16], blob[-16:]).split())
        if self.counter is not None and version != self.counter[0]:
            return False
        self.version, self.total = version, total
        return True

    def pay(self, coins):
        if coins > LIMIT or self.total + coins > DAY_CAP:
            return False
        self.total += coins
        self.version += 1
        if self.counter is not None:
            self.counter[0] += 1
        return True

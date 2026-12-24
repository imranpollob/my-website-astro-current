"""One exchange withdrawal signed with real libraries. Every key is seeded, so public: never use one.

ECDSA and Ed25519: pycryptodome. Ethereum-style recovery: py_ecc. BIP-340 Schnorr: the BIP's own
reference code (_bip340_ref.py, copied unchanged; it is demonstration code, not constant time).
"""
import random

from Crypto.Hash import SHA256, keccak
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS, eddsa
from py_ecc.secp256k1 import secp256k1 as S

import _bip340_ref as bip340

N = S.N
_rng = random.Random(7)
SECP_D = _rng.randrange(1, N)                    # the Bitcoin / Ethereum toy account key
ED_SEED = _rng.randbytes(32)                     # the Solana toy account key
MESSAGE = b"withdraw 1 coin to Bob"              # a toy withdrawal, not a real transaction
DIGEST = SHA256.new(MESSAGE).digest()


def secp_key():
    return ECC.construct(curve="secp256k1", d=SECP_D)


def ed_key():
    return eddsa.import_private_key(ED_SEED)


def ecdsa_random(seed):
    """ECDSA with a fresh secret number drawn from a (seeded, for repeatable output) generator."""
    rng = random.Random(seed)
    return DSS.new(secp_key(), "sec1", randfunc=rng.randbytes).sign(SHA256.new(MESSAGE))


def ecdsa_derived():
    return DSS.new(secp_key(), "deterministic-rfc6979").sign(SHA256.new(MESSAGE))


def ecdsa_ok(sig, message=MESSAGE):
    try:
        DSS.new(secp_key().public_key(), "sec1").verify(SHA256.new(message), sig)
        return True
    except ValueError:
        return False


def ed_sign(message=MESSAGE):
    return eddsa.new(ed_key(), "rfc8032").sign(message)


def ed_ok(sig, message=MESSAGE):
    try:
        eddsa.new(ed_key().public_key(), "rfc8032").verify(message, sig)
        return True
    except ValueError:
        return False


def schnorr_sign(aux, digest=DIGEST):
    return bip340.schnorr_sign(digest, SECP_D.to_bytes(32, "big"), aux)


def schnorr_ok(sig, digest=DIGEST):
    return bip340.schnorr_verify(digest, bip340.pubkey_gen(SECP_D.to_bytes(32, "big")), sig)


# ---------- Ethereum-style: the sender is worked out from the signature ----------
def keccak256(data):
    return keccak.new(digest_bits=256, data=data).digest()


def address(point):
    x, y = point
    return "0x" + keccak256(x.to_bytes(32, "big") + y.to_bytes(32, "big"))[-20:].hex()


def eth_sign(message=MESSAGE):
    """(v, r, s) over the Keccak hash of the toy message."""
    return S.ecdsa_raw_sign(keccak256(message), SECP_D.to_bytes(32, "big"))


def eth_recover(vrs, message=MESSAGE):
    out = S.ecdsa_raw_recover(keccak256(message), vrs)
    return address(out) if out else None


def eth_address():
    q = secp_key().public_key().pointQ
    return address((int(q.x), int(q.y)))


def eth_bytes(vrs):
    """r (32 bytes), s (32 bytes), then v (1 byte)."""
    v, r, s = vrs
    return r.to_bytes(32, "big") + s.to_bytes(32, "big") + bytes([v])


def twin(vrs):
    """The other valid signature: s becomes n - s and the recovery bit flips. No private key used."""
    v, r, s = vrs
    return (55 - v, r, N - s)

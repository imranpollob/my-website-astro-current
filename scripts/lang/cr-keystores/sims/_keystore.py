"""The Ethereum keystore (Web3 Secret Storage, version 3), composed only from library calls.

Follows the definition at ethereum.org and geth's accounts/keystore/passphrase.go:
derived key = KDF(password, salt); cipher key = DK[0..15]; mac = keccak256(DK[16..31] ++ ciphertext);
cipher = AES-128-CTR with a 16 byte iv. Vectors in _vectors.py prove the composition (vectors.py).
"""
from functools import lru_cache

from Crypto.Cipher import AES
from Crypto.Hash import SHA256, keccak
from Crypto.Protocol.KDF import PBKDF2, scrypt
from py_ecc.secp256k1 import privtopub


def keccak256(data):
    return keccak.new(data=data, digest_bits=256).digest()


@lru_cache(maxsize=None)
def _scrypt(password, salt, n, r, p, dklen):
    return scrypt(password, salt, dklen, n, r, p)


@lru_cache(maxsize=None)
def _pbkdf2(password, salt, c, dklen):
    return PBKDF2(password, salt, dklen, count=c, hmac_hash_module=SHA256)


def derive(password, kdf, params):
    salt = bytes.fromhex(params["salt"])
    if kdf == "scrypt":
        return _scrypt(password.encode(), salt, params["n"], params["r"], params["p"], params["dklen"])
    assert kdf == "pbkdf2" and params["prf"] == "hmac-sha256"
    return _pbkdf2(password.encode(), salt, params["c"], params["dklen"])


def mac_of(dk, ciphertext):
    return keccak256(dk[16:32] + ciphertext)


def ctr(key, iv, data):
    return AES.new(key, AES.MODE_CTR, nonce=b"", initial_value=iv).encrypt(data)


def seal(secret, password, kdf, params, iv):
    dk = derive(password, kdf, params)
    ct = ctr(dk[:16], iv, secret)
    return {"crypto": {"cipher": "aes-128-ctr", "cipherparams": {"iv": iv.hex()}, "ciphertext": ct.hex(),
                       "kdf": kdf, "kdfparams": dict(params), "mac": mac_of(dk, ct).hex()}, "version": 3}


def open_(file, password):
    """(secret, steps). secret is None when the MAC check fails, and then nothing is decrypted."""
    c = file["crypto"]
    dk = derive(password, c["kdf"], c["kdfparams"])
    ct = bytes.fromhex(c["ciphertext"])
    got = mac_of(dk, ct)
    steps = {"dk": dk, "mac": got, "stored": bytes.fromhex(c["mac"])}
    if got != steps["stored"]:
        return None, steps
    return ctr(dk[:16], bytes.fromhex(c["cipherparams"]["iv"]), ct), steps


def address_of(secret):
    x, y = privtopub(secret)
    return keccak256(x.to_bytes(32, "big") + y.to_bytes(32, "big"))[-20:]

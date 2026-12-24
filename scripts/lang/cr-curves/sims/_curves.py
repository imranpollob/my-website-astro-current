"""One 32-byte secret on three real curves, with pycryptodome. Keys are fixed, so every run is the same."""
from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS, eddsa

NAMES = ("secp256k1", "P-256", "Ed25519")
SECRET = SHA256.new(b"cr-curves: one secret, used on three curves").digest()


def key(name, secret=SECRET):
    if name == "Ed25519":  # RFC 8032: the 32 bytes are a seed, hashed to get the scalar
        return ECC.construct(curve="ed25519", seed=secret)
    return ECC.construct(curve=name, d=int.from_bytes(secret, "big"))


def public(name, secret=SECRET):
    return key(name, secret).public_key()


def public_hex(name):
    """First four bytes of the public key, as each library point encodes x (or the Ed25519 encoding)."""
    k = public(name)
    if name == "Ed25519":
        return k.export_key(format="raw").hex()[:8]
    return int(k.pointQ.x).to_bytes(32, "big").hex()[:8]


def sign(name, message, secret=SECRET):
    if name == "Ed25519":
        return eddsa.new(key(name, secret), "rfc8032").sign(message)
    return DSS.new(key(name, secret), "deterministic-rfc6979").sign(SHA256.new(message))


def verify(name, message, signature, secret=SECRET):
    """True if the public key on curve `name` accepts the signature. A refusal is a ValueError from the library."""
    try:
        if name == "Ed25519":
            eddsa.new(public(name, secret), "rfc8032").verify(message, signature)
        else:
            DSS.new(public(name, secret), "deterministic-rfc6979").verify(SHA256.new(message), signature)
    except ValueError as err:
        assert "not authentic" in str(err), err
        return False
    return True

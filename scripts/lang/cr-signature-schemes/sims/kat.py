"""Known-answer tests: the libraries this short relies on match the published vectors."""
import csv

from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS, eddsa

import _bip340_ref as bip340
from _vectors import ED25519, P256_SHA256, P256_X

# RFC 8032 section 7.1: Ed25519 signs to exactly the published bytes, and verifies.
for name, sk, pk, msg, sig in ED25519:
    key = eddsa.import_private_key(bytes.fromhex(sk))
    assert key.public_key().export_key(format="raw").hex() == pk
    made = eddsa.new(key, "rfc8032").sign(bytes.fromhex(msg))
    assert made.hex() == sig and len(made) == 64
    eddsa.new(key.public_key(), "rfc8032").verify(bytes.fromhex(msg), made)
print("RFC 8032 Ed25519 vectors:", len(ED25519), "ok")

# RFC 6979 A.2.5: deterministic ECDSA on P-256 (the RFC has no secp256k1 vectors).
key = ECC.construct(curve="p256", d=int(P256_X, 16))
for msg, _k, r, s in P256_SHA256:
    sig = DSS.new(key, "deterministic-rfc6979").sign(SHA256.new(msg.encode()))
    assert sig.hex().upper() == r + s
print("RFC 6979 P-256 SHA-256 vectors:", len(P256_SHA256), "ok")

# BIP-340: every row of the published CSV, including the ones that must fail.
rows = list(csv.DictReader(open("bip340-vectors.csv")))
signed = passed = failed = 0
for row in rows:
    pk, msg, sig = (bytes.fromhex(row[k]) for k in ("public key", "message", "signature"))
    if row["secret key"]:
        made = bip340.schnorr_sign(msg, bytes.fromhex(row["secret key"]), bytes.fromhex(row["aux_rand"]))
        assert made == sig and len(made) == 64
        signed += 1
    ok = bip340.schnorr_verify(msg, pk, sig)
    assert ok == (row["verification result"] == "TRUE"), row["index"]
    passed += ok
    failed += not ok
print("BIP-340 vectors:", len(rows), "rows, signed", signed, "accepted", passed, "rejected", failed)

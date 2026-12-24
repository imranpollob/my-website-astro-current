"""Known answers: the library matches the published vectors and the published curve parameters."""
from Crypto.Hash import SHA256
from Crypto.PublicKey import ECC
from Crypto.Signature import DSS, eddsa

from _facts import ED25519_P, SECP256K1_B, SECP256K1_P
from _vectors import CAVP_P256, RFC8032, SEC2_SECP256K1, SEC2_SECP256R1, SP800186_ED25519_P

# Curve parameters: one times the base point is SEC 2's G, and n times it is the zero point.
for name, want in (("secp256k1", SEC2_SECP256K1), ("P-256", SEC2_SECP256R1)):
    g = ECC.construct(curve=name, d=1).pointQ
    assert (int(g.x), int(g.y)) == (int(want["gx"], 16), int(want["gy"], 16)), name
    n = int(want["n"], 16)
    last = ECC.construct(curve=name, d=n - 1).pointQ
    assert (last + g).is_point_at_infinity(), name
    assert int(last.x) == int(g.x) and int(last.y) == int(want["p"], 16) - int(g.y), name
    print(f"{name}: G and n match SEC 2")

# The forms the cards show: p = 2^256 - 2^32 - 977, y^2 = x^3 + 7, p = 2^255 - 19.
assert int(SEC2_SECP256K1["p"], 16) == SECP256K1_P and int(SEC2_SECP256K1["a"], 16) == 0
assert int(SEC2_SECP256K1["b"], 16) == SECP256K1_B
assert int(SP800186_ED25519_P, 16) == ED25519_P
for c in (SEC2_SECP256K1, SEC2_SECP256R1):
    p, a, b, x, y = (int(c[k], 16) for k in ("p", "a", "b", "gx", "gy"))
    assert (y * y - x * x * x - a * x - b) % p == 0, "G is on the curve"
assert int(SEC2_SECP256R1["a"], 16) == int(SEC2_SECP256R1["p"], 16) - 3
print("field primes and curve equations match SEC 2 and SP 800-186")

passed = failed = 0
for msg, qx, qy, r, s, result in CAVP_P256:
    try:
        pub = ECC.construct(curve="P-256", point_x=int(qx, 16), point_y=int(qy, 16))
        sig = int(r, 16).to_bytes(32, "big") + int(s, 16).to_bytes(32, "big")
        DSS.new(pub, "fips-186-3").verify(SHA256.new(bytes.fromhex(msg)), sig)
        got = "P"
    except ValueError:
        got = "F"
    assert got == result
    passed += got == "P"
    failed += got == "F"
print(f"P-256 NIST CAVP SigVer: {passed} accepted, {failed} rejected, all as published")

for secret, pub, msg, sig in RFC8032:
    k = ECC.construct(curve="ed25519", seed=bytes.fromhex(secret))
    assert k.public_key().export_key(format="raw").hex() == pub
    m = bytes.fromhex(msg)
    assert eddsa.new(k, "rfc8032").sign(m).hex() == sig
    eddsa.new(k.public_key(), "rfc8032").verify(m, bytes.fromhex(sig))
print(f"Ed25519 RFC 8032: {len(RFC8032)} of {len(RFC8032)} vectors match")

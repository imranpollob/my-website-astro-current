"""Every key and signature size the cards show, and how much bigger the new ones are."""
from _classical import ecdsa_secp256k1, ed25519
from _fips import mldsa, slhdsa

ED, EC = ed25519(), ecdsa_secp256k1()
ML, SLH = mldsa(), slhdsa()
assert ED == (32, 64) and EC == (33, 64)
assert ML["ML-DSA-44"] == (1312, 2420) and SLH["SLH-DSA-128s"] == (32, 7856)

rows = [("ECDSA secp256k1", EC), ("Ed25519", ED), ("ML-DSA-44", ML["ML-DSA-44"]), ("SLH-DSA-128s", SLH["SLH-DSA-128s"])]
print("scheme            public key  signature  (bytes)")
for name, (pk, sig) in rows:
    print(f"{name:<18}{pk:>10}{sig:>11}")

ml_sig = ML["ML-DSA-44"][1] / ED[1]
ml_pk = ML["ML-DSA-44"][0] / ED[0]
slh_sig = SLH["SLH-DSA-128s"][1] / ED[1]
assert 37 < ml_sig < 38          # "almost forty times"
assert ml_pk == 41               # "about forty times"
assert slh_sig > 120             # "over a hundred times"
assert min(s for _, s in SLH.values()) == 7856   # even the smallest SLH-DSA signature
print(f"ML-DSA-44 signature over Ed25519: {ml_sig:.1f}x, public key: {ml_pk:.0f}x")
print(f"SLH-DSA-128s signature over Ed25519: {slh_sig:.1f}x")

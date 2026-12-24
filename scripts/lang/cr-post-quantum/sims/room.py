"""Toy model: how many Ed25519 (signature + public key) pairs fit in the room of one ML-DSA-44 pair?"""
from _classical import ed25519
from _fips import mldsa

pk, sig = ed25519()
mpk, msig = mldsa()["ML-DSA-44"]
small, big = pk + sig, mpk + msig
fits = big // small
assert (small, big, fits) == (96, 3732, 38)
print(f"one Ed25519 pair: {small} bytes; one ML-DSA-44 pair: {big} bytes; {fits} small pairs fit in the big one")

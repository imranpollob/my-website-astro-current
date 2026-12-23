"""Keccak-256 against a published known answer, before anything else is hashed."""
from _trie import EMPTY_CODE, H

# EIP-1052 states the Keccak-256 hash of empty data.
WANT = "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
assert H(b"").hex() == WANT == EMPTY_CODE.hex()
print("keccak256 of empty data:", WANT)

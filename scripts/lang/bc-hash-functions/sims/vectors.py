"""Known-answer vectors from the standards, and Bitcoin's first block."""
from _hashing import *

# NIST example values (SHA256.pdf): the message "abc".
assert sha256_hex("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
# NIST example values (SHA3-256_Msg0.pdf): the empty message.
assert sha3_256_hex(b"") == "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a"
# Original Keccak-256 of nothing, also cross-checked with `cast keccak` in cmd/.
assert keccak256_hex(b"") == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
assert keccak256_hex(b"") != sha3_256_hex(b"")
assert PAD_KECCAK != PAD_SHA3

for name, data in (("cat", SHORT), ("a million letters", LONG)):
    h = sha256_hex(data)
    assert len(h) == 64
    print(f"SHA-256 of {name}: {h}")
print("SHA3-256  of empty:", sha3_256_hex(b""))
print("Keccak-256 of empty:", keccak256_hex(b""))

header = genesis_header()
assert len(header) == 80
first, shown = genesis_hashes()
assert shown == GENESIS_HASH and shown.startswith("0000000000")
print("genesis header bytes:", len(header))
print("genesis first SHA-256:", first)
print("genesis block hash:", shown)

"""Known-answer vectors: curve, Keccak, RIPEMD-160, EIP-55, both address recipes."""
import hashlib

from py_ecc.secp256k1 import secp256k1 as other

from _ec import (G, N, P, RIPEMD160, add, base58check, compressed, eip55, eth_address, hash160, keccak256,
                 mul, pub_bytes, segwit_v0)

# SEC 2 parameters: G is on the curve, has order n, and match a second implementation.
assert (G[1] ** 2 - G[0] ** 3 - 7) % P == 0
assert (N, P) == (other.N, other.P) and G == other.G
assert mul(N - 1)[0] == (G[0], P - G[1]) and add(mul(N - 1)[0], G) is None
for k in (1, 2, 3, 12345, N - 2):
    assert mul(k)[0] == other.privtopub(k.to_bytes(32, "big")), k

assert keccak256(b"").hex() == "c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470"
assert RIPEMD160.new(b"abc").hexdigest() == "8eb208f7e05d987a9b044a8e98c6b087f15a0bfc"

# EIP-55 test cases.
for a in ("0x52908400098527886E0F7030069857D2E4169EE7", "0x8617E340B3D01FA5F11F306F4090FD50E238070D",
          "0xde709f2102306220921060314715629080e2fb77", "0x27b1fdb04752bbc536007a920d24acb045561c26",
          "0x5aAeb6053F3E94C9b9A09f33669435E7Ef1BeAed", "0xfB6916095ca1df60bB79Ce92cE3Ea74c37c5d359",
          "0xdbF03B407c01E7cD3CBea99509d93f8DDDC8C6FB", "0xD1220A0cf47c7B9Be7A2E6BA89F429762e7b9aDb"):
    assert eip55(a.lower()) == a, a

# Private key one: the public key is G itself.
pub = mul(1)[0]
assert pub == G
assert eth_address(pub) == "0x7E5F4552091A69125d5DfCb7b8C2659029395Bdf"  # also cmd/cast.sh
# BIP-173 example: the public key of private key one, and its witness program.
assert compressed(pub).hex().upper() == "0279BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798"
assert hash160(compressed(pub)).hex() == "751e76e8199196d454941c45d1b3a323f1433bd6"
assert segwit_v0(hash160(compressed(pub))) == "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4"
assert base58check(0, hash160(compressed(pub))) == "1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH"

# The walk on the card.
h = keccak256(pub_bytes(pub))
print("key one public key", len(pub_bytes(pub)), "bytes, x", pub_bytes(pub).hex()[:16])
print("keccak", h.hex())
print("dropped", h.hex()[:24], "kept", h.hex()[24:])
print("ethereum", eth_address(pub))
print("sha256", hashlib.sha256(compressed(pub)).hexdigest())
print("hash160", hash160(compressed(pub)).hex())
print("base58", base58check(0, hash160(compressed(pub))))
print("bech32", segwit_v0(hash160(compressed(pub))))

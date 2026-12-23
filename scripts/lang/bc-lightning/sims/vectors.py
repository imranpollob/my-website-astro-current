"""Check the hash and the secret generator against published test vectors.

SHA-256("abc") is the FIPS 180 example. The other five are BOLT 3, Appendix D, "Generation Tests".
"""
from _ln import generate_from_seed, sha256

assert sha256(b"abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

ZERO, ONES, BYTE1 = bytes(32), b"\xff" * 32, b"\x01" * 32
VECTORS = [
    (ZERO, 281474976710655, "02a40c85b6f28da08dfdbe0926c53fab2de6d28c10301f8f7c4073d5e42e3148"),
    (ONES, 281474976710655, "7cc854b54e3e0dcdb010d7a3fee464a9687be6e8db3be6854c475621e007a5dc"),
    (ONES, 0xaaaaaaaaaaa, "56f4008fb007ca9acf0e15b054d5c9fd12ee06cea347914ddbaed70d1c13a528"),
    (ONES, 0x555555555555, "9015daaeb06dba4ccc05b91b2f73bd54405f2be9f217fbacd3c5ac2e62327d31"),
    (BYTE1, 1, "915c75942a26bb3a433a8ce2cb0427c29ec6c1775cfc78328b57f6ba7bfeaa9c"),
]
for seed, index, want in VECTORS:
    assert generate_from_seed(seed, index).hex() == want, (index, want)

print(f"sha256 abc ok\nbolt3_vectors {len(VECTORS)} ok")

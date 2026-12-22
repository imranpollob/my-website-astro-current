"""Proof length against list size, the bytes saved, and a year of block headers."""
from _merkle import h, levels, proof, verify

for n in (8, 1024, 1_000_000):
    leaves = [h(i.to_bytes(4, "big")) for i in range(n)]
    rows = levels(leaves)
    k = len(rows) - 1
    path = proof(leaves, n // 3)
    assert len(path) == k and verify(leaves[n // 3], path, rows[-1][0])
    print(n, "items:", k, "hashes in a proof,", k * 32, "bytes")
    assert k == {8: 3, 1024: 10, 1_000_000: 20}[n]

assert 20 * 32 == 640 and 1_000_000 * 32 == 32_000_000
print("a million hashes:", 1_000_000 * 32, "bytes")

# Whitepaper section 7: 80-byte headers, a block every 10 minutes.
year = 80 * 6 * 24 * 365
assert year == 4_204_800 and round(year / 1e6, 1) == 4.2
print("headers per year:", year, "bytes")

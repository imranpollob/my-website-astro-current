"""Known answers: a NIST SHA-256 example, and the Merkle root of a real Bitcoin block.

block100000_txids.json and block100000_header.hex come from
https://blockstream.info/api/block/000000000003ba27aa200b1cecaad478d2b00432346c3f1f3986da1afd33e506/
(txids and header).
"""
import hashlib
import json

from _merkle import h, root

# NIST, "Example values", SHA256.pdf, one-block message "abc".
want = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
assert hashlib.sha256(b"abc").hexdigest() == want
print("sha256(abc) matches the NIST example")

txids = json.load(open("block100000_txids.json"))
header = bytes.fromhex(open("block100000_header.hex").read().strip())
assert len(header) == 80
block_hash = h(header)[::-1].hex()
assert block_hash == "000000000003ba27aa200b1cecaad478d2b00432346c3f1f3986da1afd33e506"
# The developer reference: hashes are joined in internal byte order (reverse of the shown id).
got = root([bytes.fromhex(t)[::-1] for t in txids])
assert got == header[36:68], "root differs from the header's"
print("block 100000:", len(txids), "transactions, header", len(header), "bytes, root matches", got[::-1].hex())

"""Merkle tree helpers shared by the sims and figures.py.

The pair rule is Bitcoin's (developer.bitcoin.org, block chain reference): hash = SHA-256 twice,
a row with an odd number of hashes pairs the last one with a copy of itself. The transactions
here are toy text lines, so no hex value made from them is a real Bitcoin root.
"""
import hashlib


def h(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def levels(leaves: list[bytes]) -> list[list[bytes]]:
    """All rows of the tree, leaf hashes first, the root row last."""
    rows = [list(leaves)]
    while len(rows[-1]) > 1:
        row = rows[-1]
        if len(row) % 2:
            row = row + [row[-1]]
        rows.append([h(row[i] + row[i + 1]) for i in range(0, len(row), 2)])
    return rows


def root(leaves):
    return levels(leaves)[-1][0]


def proof(leaves, index) -> list[tuple[str, bytes]]:
    """Sibling hashes from the leaf up, each with the side it sits on."""
    out = []
    for row in levels(leaves)[:-1]:
        if len(row) % 2:
            row = row + [row[-1]]
        sib = index ^ 1
        out.append(("left" if sib < index else "right", row[sib]))
        index //= 2
    return out


def climb(leaf: bytes, path) -> list[bytes]:
    """Every hash the verifier computes, starting with the leaf hash itself."""
    seen = [leaf]
    for side, sib in path:
        seen.append(h(sib + seen[-1]) if side == "left" else h(seen[-1] + sib))
    return seen


def verify(leaf, path, want_root) -> bool:
    return climb(leaf, path)[-1] == want_root


def equal_pair(leaves) -> bool:
    """Bitcoin Core's check: two identical hashes paired together at any level."""
    row = list(leaves)
    while len(row) > 1:
        if any(row[i] == row[i + 1] for i in range(0, len(row) - 1, 2)):
            return True
        if len(row) % 2:
            row.append(row[-1])
        row = [h(row[i] + row[i + 1]) for i in range(0, len(row), 2)]
    return False


def short(x: bytes) -> str:
    return x.hex()[:4]


# The eight toy transactions used on the cards. tx3 is the payment Bob cares about.
TXS = [
    "Carol pays Alice 1",
    "Bob pays Carol 3",
    "Alice pays Bob 5",
    "Carol pays Bob 2",
    "Alice pays Carol 4",
    "Bob pays Alice 1",
    "Carol pays Alice 6",
    "Bob pays Carol 2",
]
MINE = 2
EDITED = "Alice pays Bob 9"  # Mallory's edit of tx3


def leaves_of(txs):
    return [h(t.encode()) for t in txs]

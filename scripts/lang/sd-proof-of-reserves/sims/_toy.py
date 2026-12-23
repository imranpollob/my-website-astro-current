"""A toy exchange and a Merkle sum tree. Every balance and wallet here is made up."""
import hashlib

# (customer, balance in coins). The seventh slot is unused padding.
CUSTOMERS = [("Alice", 30), ("Bob", 20), ("Carol", 45), ("Dan", 15),
             ("Erin", 40), ("Frank", 35), ("empty", 0), ("Heidi", 15)]
WALLETS = [120, 60, 30]          # what the three toy wallets hold on the chain
SNAPSHOT_BLOCK = 900             # balances are all read at this block
SHORT_HELD = 160                 # the cheating case: the exchange holds only this
FAKE_SLOT, FAKE_BALANCE = 6, -50


def sha(*parts):
    return hashlib.sha256(b"".join(parts)).digest()


def num(v):
    return v.to_bytes(16, "big", signed=True)


def leaf(name, balance):
    """A node is (sum, hash). The salt is fixed only to keep the toy repeatable."""
    return (balance, sha(b"\x00", ("salt-7:" + name).encode()))


def parent(left, right):
    """Binds BOTH child amounts and both child hashes."""
    return (left[0] + right[0], sha(b"\x01", num(left[0]), left[1], num(right[0]), right[1]))


def build(leaves):
    levels = [list(leaves)]
    while len(levels[-1]) > 1:
        row = levels[-1]
        levels.append([parent(row[i], row[i + 1]) for i in range(0, len(row), 2)])
    return levels


def prove(levels, index):
    return [levels[d][(index >> d) ^ 1] for d in range(len(levels) - 1)]


def verify(node, index, proof, root):
    """Returns (ok, reason, running sums). Refuses any amount below zero."""
    sums = [node[0]]
    for depth, sib in enumerate(proof):
        if node[0] < 0 or sib[0] < 0:
            return False, "negative", sums
        node = parent(sib, node) if (index >> depth) & 1 else parent(node, sib)
        sums.append(node[0])
    return node == root, "ok" if node == root else "root mismatch", sums


def honest_leaves():
    return [leaf(n, b) for n, b in CUSTOMERS]


def cheating_leaves():
    out = honest_leaves()
    out[FAKE_SLOT] = leaf("nobody", FAKE_BALANCE)
    return out

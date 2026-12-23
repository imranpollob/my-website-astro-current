"""Shared toy model for the ds-logs sims: a tiny chain of payments and the balances it implies.

One block holds one payment, so block height and log offset are the same number.
Hashes are real SHA-256, cut to four hex digits for the cards: a toy block format, not any chain's.
"""
import hashlib

# (sender, receiver, coins). A sender of None creates the starting coins in block 0.
MAIN = [
    (None, "Alice", 10),
    ("Alice", "Bob", 3),
    ("Bob", "taxi", 1),
    ("Alice", "cafe", 2),
    ("Bob", "Alice", 1),
    ("Alice", "Bob", 4),
]
# The branch that replaces blocks four and five, and adds a six.
FORK = [
    ("Alice", "taxi", 1),
    ("Bob", "cafe", 2),
    ("taxi", "Alice", 1),
]


def apply(balances, pay, sign=1):
    """Apply one payment (sign=1) or undo it (sign=-1)."""
    src, dst, n = pay
    if src is not None:
        balances[src] = balances.get(src, 0) - sign * n
    balances[dst] = balances.get(dst, 0) + sign * n
    return balances


def replay(entries):
    """State after applying every entry to an empty table, refusing overdrafts."""
    balances = {}
    for pay in entries:
        apply(balances, pay)
        assert min(balances.values()) >= 0, (pay, balances)
    return balances


def hashes(entries):
    """Each block's short hash covers its parent's, so a different block changes every later hash."""
    parent, out = "0000", []
    for height, pay in enumerate(entries):
        parent = hashlib.sha256(f"{parent}|{height}|{pay}".encode()).hexdigest()[:4]
        out.append(parent)
    return out


def shard(key, count):
    """Toy shard choice: hash of the key, mod the number of shards."""
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], "big") % count


def changes(entries):
    """One (height, address, delta) change per address for every payment, in chain order."""
    out = []
    for height, (src, dst, n) in enumerate(entries):
        if src is not None:
            out.append((height, src, -n))
        out.append((height, dst, n))
    return out


def split(items, count):
    """Put each change in the shard its address hashes to, keeping order."""
    lanes = [[] for _ in range(count)]
    for c in items:
        lanes[shard(c[1], count)].append(c)
    return lanes


def show(balances, names=("Alice", "Bob", "cafe", "taxi")):
    return " ".join(f"{n}={balances.get(n, 0)}" for n in names)

"""A toy node: a few accounts, a block of payments and a toy state root.

The root is SHA-256 over the sorted accounts, NOT Ethereum's Merkle Patricia trie. No fees, no gas.
"""
import hashlib

START = {"Alice": (8, 0), "Bob": (0, 0), "Carol": (5, 0), "Mallory": (1, 0)}   # name: (balance, nonce)
BLOCK = [  # signer, sender, receiver, amount, nonce
    ("Alice", "Alice", "Bob", 3, 0),
    ("Carol", "Carol", "Alice", 1, 0),
]


FORGED_GIFT = 1000   # what Mallory's forged block claims to hand Mallory


def forged(state):
    """The state Mallory's header claims: the honest one plus money from nowhere."""
    new = dict(state)
    bal, n = new["Mallory"]
    new["Mallory"] = (bal + FORGED_GIFT, n)
    return new


def root(state):
    text = "".join(f"{n}:{b}:{k};" for n, (b, k) in sorted(state.items()))
    return hashlib.sha256(text.encode()).hexdigest()


def apply(state, tx):
    """Return the new state, or raise ValueError when the payment breaks a rule."""
    signer, sender, to, amount, nonce = tx
    bal, n = state[sender]
    if signer != sender:          # stands in for the signature check
        raise ValueError("bad signature")
    if nonce != n:
        raise ValueError("bad nonce")
    if amount > bal:
        raise ValueError("not enough balance")
    new = dict(state)
    new[sender] = (bal - amount, n + 1)
    new[to] = (new[to][0] + amount, new[to][1])
    return new


def run_block(state, txs):
    steps = [state]
    for tx in txs:
        steps.append(apply(steps[-1], tx))
    return steps


def check_block(state, txs, claimed_root):
    """What a full node does: run every payment itself, then compare roots."""
    try:
        after = run_block(state, txs)[-1]
    except ValueError as e:
        return False, str(e)
    if root(after) != claimed_root:
        return False, "state root mismatch"
    return True, "ok"

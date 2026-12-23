"""Brute-force checks over small histories of one value (a register).

An operation is (client, kind, value, start, end), with kind "w" (write) or "r" (read).
"""
from itertools import permutations


def legal(order, first):
    """Does every read in this one-at-a-time order return the latest write before it?"""
    value = first
    for _, kind, v, _, _ in order:
        if kind == "w":
            value = v
        elif v != value:
            return False
    return True


def keeps_real_time(order):
    """An operation that ended before another began must come first."""
    return all(not (b[4] < a[3]) for i, a in enumerate(order) for b in order[i + 1:])


def keeps_client_order(order):
    """Each client's own operations stay in the order that client issued them."""
    return all(not (a[0] == b[0] and b[4] < a[3]) for i, a in enumerate(order) for b in order[i + 1:])


def linearizable(ops, first):
    return next((list(p) for p in permutations(ops) if keeps_real_time(p) and legal(p, first)), None)


def sequential(ops, first):
    return next((list(p) for p in permutations(ops) if keeps_client_order(p) and legal(p, first)), None)


def read_your_writes(ops):
    """Values are versions that only grow: a client's read is never older than its own earlier write."""
    return all(r[2] >= w[2] for w in ops for r in ops
               if w[1] == "w" and r[1] == "r" and w[0] == r[0] and w[4] < r[3])


def monotonic_reads(ops):
    """A client's later read is never older than its earlier read."""
    return all(b[2] >= a[2] for a in ops for b in ops
               if a[1] == b[1] == "r" and a[0] == b[0] and a[4] < b[3])

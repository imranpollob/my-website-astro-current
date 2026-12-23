"""Shared helpers: validators are numbered 1..n, a quorum is any set of q of them."""
from itertools import combinations


def quorums(n, q):
    return [frozenset(c) for c in combinations(range(1, n + 1), q)]


def min_overlap(n, q):
    """Fewest validators two different quorums of size q can share."""
    return min(len(a & b) for a in quorums(n, q) for b in quorums(n, q))


def min_honest_overlap(n, q, f):
    """Fewest honest validators two quorums share, over every choice of f liars."""
    return min(len((a & b) - liars)
               for liars in quorums(n, f) for a in quorums(n, q) for b in quorums(n, q))


def names(s):
    return " ".join(f"V{i}" for i in sorted(s))


def yes_votes(choice, liars, block):
    """Honest validators vote once, for choice[i]. A liar says yes to every block."""
    return sorted(set(i for i, c in choice.items() if c == block) | set(liars))

"""A toy leaderless store: replicas hold (version, value); a write or a read touches a group of them.

Nothing here is a measurement of a real database. Servers may be down or slow, never dishonest.
"""
from itertools import combinations


def servers(n):
    return [f"S{i}" for i in range(1, n + 1)]


def groups(names, k):
    """Every group of k servers."""
    return [set(g) for g in combinations(names, k)]


def fresh(n, version=1, value="old"):
    return {s: (version, value) for s in servers(n)}


def write(store, reached, version, value):
    """The write lands on the servers it reached. Nothing is undone if too few were reached."""
    for s in reached:
        if version > store[s][0]:
            store[s] = (version, value)


def read(store, asked):
    """Return the newest (version, value) among the servers asked."""
    return max(store[s] for s in sorted(asked))

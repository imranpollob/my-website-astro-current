"""Shared definitions. Percentiles use the nearest-rank rule: the value at position ceil(p% of n)."""


def percentile(values, p):
    ordered = sorted(values)
    rank = -(-len(ordered) * p // 100)          # ceiling without floats for whole p
    return ordered[int(rank) - 1]


def mean(values):
    return sum(values) / len(values)

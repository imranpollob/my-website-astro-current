"""Merge Triplets to Form Target Triplet: every rung, as its own function. Python 3.12."""
from itertools import combinations


def can_form_by_groups(triplets, target):
    """Rung 1: every merge result is the column by column max of a group, so try them all."""
    for size in range(1, len(triplets) + 1):
        for group in combinations(triplets, size):
            if [max(column) for column in zip(*group)] == list(target):
                return True
    return False


def can_form(triplets, target):
    x, y, z = target
    got_x = got_y = got_z = 0
    for a, b, c in triplets:
        if a <= x and b <= y and c <= z:
            got_x = max(got_x, a)
            got_y = max(got_y, b)
            got_z = max(got_z, c)
    return [got_x, got_y, got_z] == target


def can_form_no_filter(triplets, target):
    """The bug: each target number appears somewhere in its place, so it says yes."""
    return all(any(row[k] == target[k] for row in triplets) for k in range(3))


# ---------- traces the animations show ----------
def merge(first, second):
    """The one allowed operation: what the second row becomes."""
    return [max(a, b) for a, b in zip(first, second)]


def sweep_trace(triplets, target):
    """For each row in order: (index, safe, running result after it)."""
    got, steps = [0, 0, 0], []
    for i, row in enumerate(triplets):
        safe = all(v <= t for v, t in zip(row, target))
        if safe:
            got = merge(row, got)
        steps.append((i, safe, list(got)))
    return steps


def group_result(triplets, group):
    """The row made by merging the rows at these indexes."""
    return [max(column) for column in zip(*(triplets[i] for i in group))]


def groups_holding(n, index):
    """How many non-empty groups of n rows include this row, and how many groups there are."""
    groups = [g for size in range(1, n + 1) for g in combinations(range(n), size)]
    return sum(index in g for g in groups), len(groups)

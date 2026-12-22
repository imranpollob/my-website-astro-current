"""Median of Two Sorted Arrays (LeetCode 4). Every rung is its own function.

The code cards show slices of median, line for line.
"""
from math import inf


def median_merge(a, b):
    """Rung 1: merge everything into one list, then read the middle."""
    merged = []
    i = j = 0
    while i < len(a) or j < len(b):
        if j == len(b) or (i < len(a) and a[i] <= b[j]):
            merged.append(a[i])
            i += 1
        else:
            merged.append(b[j])
            j += 1
    mid = len(merged) // 2
    if len(merged) % 2 == 1:
        return merged[mid]
    return (merged[mid - 1] + merged[mid]) / 2


def median_count(a, b):
    """Rung 2: the same steps, but stop at the middle and keep only the last two numbers."""
    total = len(a) + len(b)
    i = j = 0
    before = now = 0
    for _ in range(total // 2 + 1):
        before = now
        if j == len(b) or (i < len(a) and a[i] <= b[j]):
            now = a[i]
            i += 1
        else:
            now = b[j]
            j += 1
    if total % 2 == 1:
        return now
    return (before + now) / 2


def median(a, b):
    """Rung 3: halve the places where the shorter list can be cut."""
    if len(a) > len(b):
        a, b = b, a
    total = len(a) + len(b)
    half = (total + 1) // 2
    low, high = 0, len(a)
    while low <= high:
        i = (low + high) // 2
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < len(a) else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < len(b) else inf
        if a_left > b_right:
            high = i - 1
        elif b_left > a_right:
            low = i + 1
        else:
            break
    left = max(a_left, b_left)
    if total % 2 == 1:
        return left
    return (left + min(a_right, b_right)) / 2


def median_bug(a, b):
    """median without the swap: the cut in b can fall outside b."""
    total = len(a) + len(b)
    half = (total + 1) // 2
    low, high = 0, len(a)
    while low <= high:
        i = (low + high) // 2
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < len(a) else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < len(b) else inf
        if a_left > b_right:
            high = i - 1
        elif b_left > a_right:
            low = i + 1
        else:
            break
    left = max(a_left, b_left)
    if total % 2 == 1:
        return left
    return (left + min(a_right, b_right)) / 2


# ---------- the traces the walks show ----------
def trace_merge(a, b):
    """Each step of the merge: (list it came from, index in that list, value)."""
    i = j = 0
    steps = []
    while i < len(a) or j < len(b):
        if j == len(b) or (i < len(a) and a[i] <= b[j]):
            steps.append(("a", i, a[i]))
            i += 1
        else:
            steps.append(("b", j, b[j]))
            j += 1
    return steps


def trace_cut(a, b, swap=True):
    """Each try of the cut search: (low, high, i, j, a_left, a_right, b_left, b_right, verdict)."""
    if swap and len(a) > len(b):
        a, b = b, a
    half = (len(a) + len(b) + 1) // 2
    low, high = 0, len(a)
    steps = []
    while low <= high:
        i = (low + high) // 2
        j = half - i
        a_left = a[i - 1] if i > 0 else -inf
        a_right = a[i] if i < len(a) else inf
        b_left = b[j - 1] if j > 0 else -inf
        b_right = b[j] if j < len(b) else inf
        verdict = "left" if a_left > b_right else "right" if b_left > a_right else "fits"
        steps.append((low, high, i, j, a_left, a_right, b_left, b_right, verdict))
        if verdict == "left":
            high = i - 1
        elif verdict == "right":
            low = i + 1
        else:
            break
    return steps

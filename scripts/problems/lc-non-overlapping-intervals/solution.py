"""Non Overlapping Intervals (LeetCode 435). Every rung is its own function.

Two intervals overlap when they share more than one point, so [1, 2] and [2, 3]
only touch and do NOT overlap. We return how many intervals must be removed.
Removing the fewest is the same as keeping the most, so every rung finds the
biggest group that can stay, and the answer is n minus that.
The code card shows erase_overlap_intervals line for line (its names are short to fit).
"""


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def is_clear(group):
    """True when no two intervals in the group overlap."""
    return all(not overlaps(group[i], group[j]) for i in range(len(group)) for j in range(i + 1, len(group)))


def erase_brute(intervals):
    """Rung 1: try every group of intervals to keep. 2 to the n groups."""
    n = len(intervals)
    best = 0
    for mask in range(1 << n):
        group = [intervals[i] for i in range(n) if mask >> i & 1]
        if len(group) > best and is_clear(group):
            best = len(group)
    return n - best


def erase_dp(intervals):
    """Rung 2: sorted by start, best[i] is the biggest clear group that ends with interval i."""
    ivs = sorted(intervals)
    best = []
    for i, (start, end) in enumerate(ivs):
        best.append(1 + max((best[j] for j in range(i) if ivs[j][1] <= start), default=0))
    return len(ivs) - max(best)


# Rung 3: sort by end, keep whatever fits, remove the rest.
def erase_overlap_intervals(ivs):
    ivs = sorted(ivs, key=lambda r: r[1])
    removed, free_at = 0, float("-inf")
    for start, end in ivs:
        if start >= free_at:
            free_at = end
        else:
            removed += 1
    return removed


# ---- the wrong versions the cards show (never the answer) ----
def bug_by_start(intervals):
    """Sort by start and keep whatever fits. A long early interval ruins it."""
    removed = 0
    free_at = float("-inf")
    for start, end in sorted(intervals):
        if start >= free_at:
            free_at = end
        else:
            removed += 1
    return removed


def bug_strict(intervals):
    """Sort by end, but treat touching as overlapping."""
    removed = 0
    free_at = float("-inf")
    for start, end in sorted(intervals, key=lambda r: r[1]):
        if start > free_at:
            free_at = end
        else:
            removed += 1
    return removed


# ---- traces the walk animations show ----
def dp_trace(intervals):
    """(intervals sorted by start, best list, for each i the list of j it can follow)."""
    ivs = sorted(intervals)
    best, follows = [], []
    for i, (start, end) in enumerate(ivs):
        ok = [j for j in range(i) if ivs[j][1] <= start]
        follows.append(ok)
        best.append(1 + max((best[j] for j in ok), default=0))
    return ivs, best, follows


def greedy_trace(intervals):
    """One row per sorted interval: (interval, action, free_at after, removed so far)."""
    rows = []
    removed = 0
    free_at = float("-inf")
    for start, end in sorted(intervals, key=lambda r: r[1]):
        if start >= free_at:
            free_at = end
            rows.append(((start, end), "keep", free_at, removed))
        else:
            removed += 1
            rows.append(((start, end), "skip", free_at, removed))
    return rows


def clear_groups(intervals):
    """Brute force numbers: (all groups, clear groups, size of the biggest clear group)."""
    n = len(intervals)
    clear, top = 0, 0
    for mask in range(1 << n):
        group = [intervals[i] for i in range(n) if mask >> i & 1]
        if is_clear(group):
            clear += 1
            top = max(top, len(group))
    return 1 << n, clear, top

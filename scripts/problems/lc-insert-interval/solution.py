"""Insert Interval (LeetCode 57). Every rung is its own function.

The blocks are sorted by start and never overlap. Two ranges overlap when they share at
least one point, so [2, 4] and [4, 6] overlap. The sort-cost card shows insert_sort_merge
(the obvious way) and the code card shows insert (the better way), line for line.
"""


def insert_sort_merge(intervals, new):
    ivs = sorted(intervals + [new])
    out = []
    for start, end in ivs:
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def insert(intervals, new):
    start, end = new
    left, right = [], []
    for s, e in intervals:
        if e < start:
            left.append([s, e])
        elif s > end:
            right.append([s, e])
        else:
            start = min(start, s)
            end = max(end, e)
    return left + [[start, end]] + right


# ---- the wrong version the "watch out" card shows (never the answer) ----
def bug_touch(intervals, new):
    """Uses <= and >= to skip a block, so blocks that only touch the new range are not merged."""
    start, end = new
    left, right = [], []
    for s, e in intervals:
        if e <= start:
            left.append([s, e])
        elif s >= end:
            right.append([s, e])
        else:
            start, end = min(start, s), max(end, e)
    return left + [[start, end]] + right


# ---- traces the walk animations show ----
def trace(intervals, new):
    """One step per block: (block, group, start, end) where start, end is the new range after the step."""
    start, end = new
    steps = []
    for s, e in intervals:
        if e < start:
            group = "before"
        elif s > end:
            group = "after"
        else:
            group = "touch"
            start, end = min(start, s), max(end, e)
        steps.append(((s, e), group, start, end))
    return steps


def sweep_trace(intervals, new):
    """The obvious way's walk: the sorted list, then the blocks after each range is swept."""
    ivs = sorted(intervals + [new])
    out, snaps = [], []
    for start, end in ivs:
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
        snaps.append([list(b) for b in out])
    return ivs, snaps

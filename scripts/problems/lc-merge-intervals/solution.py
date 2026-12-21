"""Merge Intervals (LeetCode 56). Every rung is its own function.

Two ranges overlap when they share at least one point, so [2, 6] and [6, 9] overlap.
The code cards show merge_brute (overview) and merge line for line.
"""


def overlaps(a, b):
    return a[0] <= b[1] and b[0] <= a[1]


def merge_brute(intervals):
    ivs = [list(r) for r in intervals]
    merged = True
    while merged:
        merged = False
        for i in range(len(ivs)):
            for j in range(i + 1, len(ivs)):
                if overlaps(ivs[i], ivs[j]):
                    ivs[i] = [min(ivs[i][0], ivs[j][0]), max(ivs[i][1], ivs[j][1])]
                    del ivs[j]
                    merged = True
                    break
            if merged:
                break
    return sorted(ivs)


def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


# ---- the wrong versions the "watch out" cards show (never the answer) ----
def bug_no_sort(intervals):
    blocks = []
    for start, end in intervals:
        if blocks and start <= blocks[-1][1]:
            blocks[-1][1] = max(blocks[-1][1], end)
        else:
            blocks.append([start, end])
    return blocks


def bug_strict(intervals):
    blocks = []
    for start, end in sorted(intervals):
        if blocks and start < blocks[-1][1]:
            blocks[-1][1] = max(blocks[-1][1], end)
        else:
            blocks.append([start, end])
    return blocks


def bug_copy_end(intervals):
    blocks = []
    for start, end in sorted(intervals):
        if blocks and start <= blocks[-1][1]:
            blocks[-1][1] = end
        else:
            blocks.append([start, end])
    return blocks


# ---- traces the walks show ----
def trace_brute(intervals):
    """Each merge the brute force makes: (i, j, a, b, merged, list after). Ends with the final scan finding nothing."""
    ivs = [list(r) for r in intervals]
    steps = []
    while True:
        found = False
        for i in range(len(ivs)):
            for j in range(i + 1, len(ivs)):
                if overlaps(ivs[i], ivs[j]):
                    a, b = tuple(ivs[i]), tuple(ivs[j])
                    ivs[i] = [min(a[0], b[0]), max(a[1], b[1])]
                    del ivs[j]
                    steps.append((i, j, a, b, tuple(ivs[i]), [tuple(r) for r in ivs]))
                    found = True
                    break
            if found:
                break
        if not found:
            return steps


def trace(intervals):
    """One sweep: (start, end, action, blocks after). action is new, stretch or keep (inside the block already)."""
    blocks, steps = [], []
    for start, end in sorted(intervals):
        if blocks and start <= blocks[-1][1]:
            action = "stretch" if end > blocks[-1][1] else "keep"
            blocks[-1][1] = max(blocks[-1][1], end)
        else:
            action = "new"
            blocks.append([start, end])
        steps.append((start, end, action, [tuple(b) for b in blocks]))
    return steps


def pair_checks_one_scan(n):
    return n * (n - 1) // 2


def checks_log(intervals):
    """Every pair merge_brute compares, scan by scan: a list of scans, each a list of (a, b, hit)."""
    ivs = [list(r) for r in intervals]
    scans = []
    while True:
        scan, found = [], False
        for i in range(len(ivs)):
            for j in range(i + 1, len(ivs)):
                hit = overlaps(ivs[i], ivs[j])
                scan.append((tuple(ivs[i]), tuple(ivs[j]), hit))
                if hit:
                    ivs[i] = [min(ivs[i][0], ivs[j][0]), max(ivs[i][1], ivs[j][1])]
                    del ivs[j]
                    found = True
                    break
            if found:
                break
        scans.append(scan)
        if not found:
            return scans

def merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def insert(ivs, new):
    start, end = new
    out, i, n = [], 0, len(ivs)
    while i < n and ivs[i][1] < start:
        out.append(ivs[i])
        i += 1
    while i < n and ivs[i][0] <= end:
        start = min(start, ivs[i][0])
        end = max(end, ivs[i][1])
        i += 1
    out.append([start, end])
    return out + ivs[i:]


def intersect(a, b):
    i = j = 0
    out = []
    while i < len(a) and j < len(b):
        lo = max(a[i][0], b[j][0])
        hi = min(a[i][1], b[j][1])
        if lo <= hi:
            out.append([lo, hi])
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out

"""Trapping Rain Water (LeetCode 42). Every rung is its own function.

The code cards show trap_look and trap line for line.
"""
from itertools import accumulate


def trap_look(bars):
    water = 0
    for i, bar in enumerate(bars):
        lwall = max(bars[:i + 1])
        rwall = max(bars[i:])
        level = min(lwall, rwall)
        water += level - bar
    return water


def trap_lists(bars):
    """The middle rung: write the tallest so far down once from each side, then add up."""
    lwalls = list(accumulate(bars, max))
    rwalls = list(accumulate(bars[::-1], max))[::-1]
    return sum(min(a, b) - bar for a, b, bar in zip(lwalls, rwalls, bars))


def trap(bars):
    left, right = 0, len(bars) - 1
    lwall, rwall = bars[left], bars[right]
    water = 0
    while left < right:
        if lwall < rwall:
            left += 1
            lwall = max(lwall, bars[left])
            water += lwall - bars[left]
        else:
            right -= 1
            rwall = max(rwall, bars[right])
            water += rwall - bars[right]
    return water


# ---------- not shown as code: the oracle, the traces, the counters and the bug ----------
def trap_by_layers(bars):
    """Count wet cells one layer at a time. It never asks for a tallest bar, so it checks the rungs.

    In each layer, a gap is wet when it lies between the first and the last bar that reach that layer.
    """
    wet = 0
    for y in range(1, max(bars) + 1):
        solid = [i for i, b in enumerate(bars) if b >= y]
        wet += solid[-1] - solid[0] + 1 - len(solid)
    return wet


def trap_by_flow(bars):
    """Fill everything to the top, then let water fall out of the open ends until nothing moves."""
    level = [max(bars)] * len(bars)
    moved = True
    while moved:
        moved = False
        for i, b in enumerate(bars):
            around = min(level[i - 1] if i else 0, level[i + 1] if i + 1 < len(bars) else 0)
            new = max(b, min(level[i], around))
            if new != level[i]:
                level[i], moved = new, True
    return sum(level) - sum(bars)


def per_bar(bars):
    """For each bar: (left wall, right wall, level, units of water on it)."""
    out = []
    for i, b in enumerate(bars):
        lw, rw = max(bars[:i + 1]), max(bars[i:])
        out.append((lw, rw, min(lw, rw), min(lw, rw) - b))
    return out


def steps(bars):
    """The walk: (side that moved, left, right, left wall, right wall, units added, water so far)."""
    left, right = 0, len(bars) - 1
    lwall, rwall, water, out = bars[left], bars[right], 0, []
    while left < right:
        if lwall < rwall:
            left += 1
            lwall = max(lwall, bars[left])
            add, side = lwall - bars[left], "left"
        else:
            right -= 1
            rwall = max(rwall, bars[right])
            add, side = rwall - bars[right], "right"
        water += add
        out.append((side, left, right, lwall, rwall, add, water))
    return out


def look_count(n):
    """Bars read by trap_look: each turn reads bars[:i + 1] and bars[i:]."""
    return sum(len(range(0, i + 1)) + len(range(i, n)) for i in range(n))


def lists_counted(bars):
    """trap_lists with its three passes written out and counted: (water, bars visited, numbers kept)."""
    visits, lwalls, rwalls, wall = 0, [], [], 0
    for bar in bars:
        visits += 1
        wall = max(wall, bar)
        lwalls.append(wall)
    wall = 0
    for bar in reversed(bars):
        visits += 1
        wall = max(wall, bar)
        rwalls.append(wall)
    rwalls.reverse()
    water = 0
    for lwall, rwall, bar in zip(lwalls, rwalls, bars):
        visits += 1
        water += min(lwall, rwall) - bar
    return water, visits, len(lwalls) + len(rwalls)


def trap_measure_first_bug(bars):
    """The Watch out bug: it adds water before it raises the wall. Returns the units added per step."""
    left, right = 0, len(bars) - 1
    lwall, rwall, out = bars[left], bars[right], []
    while left < right:
        if lwall < rwall:
            left += 1
            out.append(lwall - bars[left])
            lwall = max(lwall, bars[left])
        else:
            right -= 1
            out.append(rwall - bars[right])
            rwall = max(rwall, bars[right])
    return out

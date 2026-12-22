"""Partition Labels: every rung, as its own function. Python 3.12."""

from itertools import combinations


def is_valid(pieces):
    """True when no letter shows up in two different pieces."""
    seen = set()
    for piece in pieces:
        letters = set(piece)
        if letters & seen:
            return False
        seen |= letters
    return True


def partition_every_cut(s):
    """Rung 1: try every set of cuts, keep the legal one with the most pieces."""
    gaps = range(1, len(s))
    best = [len(s)]
    for count in range(1, len(s)):
        for cuts in combinations(gaps, count):
            edges = [0, *cuts, len(s)]
            pieces = [s[a:b] for a, b in zip(edges, edges[1:])]
            if is_valid(pieces) and len(pieces) > len(best):
                best = [len(p) for p in pieces]
    return best


def crosses(s, gap):
    """True when some letter sits on both sides of the gap."""
    for a in s[:gap]:
        for b in s[gap:]:
            if a == b:
                return True
    return False


def partition_each_gap(s):
    """Rung 2: judge every gap on its own, and cut at every safe one."""
    sizes, start = [], 0
    for gap in range(1, len(s) + 1):
        if not crosses(s, gap):
            sizes.append(gap - start)
            start = gap
    return sizes


def partition_labels(s):
    last = {c: i for i, c in enumerate(s)}
    sizes, start, end = [], 0, 0
    for i, c in enumerate(s):
        end = max(end, last[c])
        if i == end:
            sizes.append(i - start + 1)
            start = i + 1
    return sizes


def partition_no_max(s):
    """The bug: the newest letter overwrites the end, so the end can shrink."""
    last = {c: i for i, c in enumerate(s)}
    sizes, start = [], 0
    for i, c in enumerate(s):
        end = last[c]
        if i == end:
            sizes.append(i - start + 1)
            start = i + 1
    return sizes


# ---------- traces and counts the animations show ----------
def pieces_of(s, sizes):
    out, at = [], 0
    for n in sizes:
        out.append(s[at:at + n])
        at += n
    return out


def crossing_letters(s, gap):
    """The letters found on both sides of the gap."""
    return sorted(set(s[:gap]) & set(s[gap:]))


def sweep_trace(s):
    """For each index: (index, letter, its last spot, end after, piece size cut here or None)."""
    last = {c: i for i, c in enumerate(s)}
    out, start, end = [], 0, 0
    for i, c in enumerate(s):
        end = max(end, last[c])
        size = None
        if i == end:
            size, start = i - start + 1, i + 1
        out.append((i, c, last[c], end, size))
    return out


def gap_looks(s):
    """How many letter pairs rung 2 compares."""
    looks = 0
    for gap in range(1, len(s) + 1):
        found = False
        for a in s[:gap]:
            for b in s[gap:]:
                looks += 1
                if a == b:
                    found = True
                    break
            if found:
                break
    return looks


def block_string(n=500):
    """A long input for rung 2: all 26 letters, each in one solid block."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    return "".join(letters[i * 26 // n] for i in range(n))

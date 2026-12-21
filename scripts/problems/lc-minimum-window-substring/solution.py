"""Minimum Window Substring (LeetCode 76). Every rung is its own function.

The code card shows min_window line for line.
"""
from collections import Counter


def covers(window, t):
    """True when window holds every letter of t, duplicates included."""
    have = Counter(window)
    return all(have[ch] >= k for ch, k in Counter(t).items())


def min_window_oracle(s, t):
    """The slowest, simplest check: try every stretch. Used by the tests only."""
    best = ""
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if covers(s[i:j], t) and (not best or j - i < len(best)):
                best = s[i:j]
    return best


def min_window_brute(s, t):
    """The obvious way: from every start, grow the end until the stretch holds all of t."""
    best = ""
    for start in range(len(s)):
        need, missing = Counter(t), len(t)
        for end in range(start, len(s)):
            if need[s[end]] > 0:
                missing -= 1
            need[s[end]] -= 1
            if missing == 0:
                if not best or end - start + 1 < len(best):
                    best = s[start:end + 1]
                break
    return best


def min_window(s, t):
    need, have = Counter(t), Counter()
    missing, left = len(t), 0
    start, size = 0, len(s) + 1
    for right, ch in enumerate(s):
        have[ch] += 1
        if have[ch] <= need[ch]:
            missing -= 1
        while missing == 0:
            if right - left + 1 < size:
                start = left
                size = right - left + 1
            out = s[left]
            if have[out] <= need[out]:
                missing += 1
            have[out] -= 1
            left += 1
    if size > len(s):
        return ""
    return s[start:start + size]


def min_window_spare_bug(s, t):
    """The bug on the Watch out card: every letter of t lowers missing, spare copies too."""
    need, have = Counter(t), Counter()
    missing, left = len(t), 0
    start, size = 0, len(s) + 1
    for right, ch in enumerate(s):
        have[ch] += 1
        if ch in need:
            missing -= 1
        while missing == 0:
            if right - left + 1 < size:
                start = left
                size = right - left + 1
            out = s[left]
            if out in need:
                missing += 1
            have[out] -= 1
            left += 1
    if size > len(s):
        return ""
    return s[start:start + size]


# ---------- traces the animations show ----------
def brute_runs(s, t):
    """For each start: (start, end) of the first covering stretch s[start:end+1], or (start, None)."""
    out = []
    for start in range(len(s)):
        need, missing, stop = Counter(t), len(t), None
        for end in range(start, len(s)):
            if need[s[end]] > 0:
                missing -= 1
            need[s[end]] -= 1
            if missing == 0:
                stop = end
                break
        out.append((start, stop))
    return out


def trace(s, t):
    """Events of min_window in order.

    ("in", right, letter, have_after, missing_after)    the right edge takes a letter
    ("check", left, right, size_after)                  nothing is missing: measure the window
    ("out", left, letter, have_after, missing_after)    the left edge drops a letter
    size_after is the best size so far (len(s) + 1 means none yet).
    """
    need, have = Counter(t), Counter()
    missing, left = len(t), 0
    start, size = 0, len(s) + 1
    ev = []
    for right, ch in enumerate(s):
        have[ch] += 1
        if have[ch] <= need[ch]:
            missing -= 1
        ev.append(("in", right, ch, have[ch], missing))
        while missing == 0:
            if right - left + 1 < size:
                start = left
                size = right - left + 1
            ev.append(("check", left, right, size))
            out = s[left]
            if have[out] <= need[out]:
                missing += 1
            have[out] -= 1
            ev.append(("out", left, out, have[out], missing))
            left += 1
    return ev


# ---------- operation counts for the cost card ----------
def brute_reads(s, t):
    """Letters read by the obvious way: each start reads up to its covering end (or to the end of s)."""
    total = 0
    for start, stop in brute_runs(s, t):
        total += (stop - start + 1) if stop is not None else len(s) - start
    return total


def window_moves(s):
    """The right edge moves once per letter; the left edge at most once per letter."""
    return 2 * len(s)

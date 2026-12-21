"""Longest Substring Without Repeating Characters (LeetCode 3). Every rung is its own function.

The code cards show longest_brute, longest_window and longest_jump line for line.
"""


def longest_oracle(s):
    """The slowest, simplest check: try every stretch. Used by the tests only."""
    best = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            if len(set(s[i:j])) == j - i:
                best = max(best, j - i)
    return best


def longest_brute(s):
    best = 0
    for start in range(len(s)):
        end = start
        while end < len(s) and s[end] not in s[start:end]:
            end += 1
        best = max(best, end - start)
    return best


def longest_window(s):
    seen = set()
    left = best = 0
    for right, ch in enumerate(s):
        while ch in seen:
            seen.remove(s[left])
            left += 1
        seen.add(ch)
        best = max(best, right - left + 1)
    return best


def longest_jump(s):
    last = {}
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last:
            left = max(left, last[ch] + 1)
        last[ch] = right
        best = max(best, right - left + 1)
    return best


def longest_jump_no_max(s):
    """The bug on the Watch out card: trust the last position even when it is stale."""
    last = {}
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best


# ---------- traces the animations show ----------
def brute_runs(s):
    """For each start: (start, end, stopper). The run is s[start:end]; stopper is the index of the
    letter that repeats (the run stops there), or None when the run reaches the end of the string."""
    out = []
    for start in range(len(s)):
        end = start
        while end < len(s) and s[end] not in s[start:end]:
            end += 1
        out.append((start, end, end if end < len(s) else None))
    return out


def window_trace(s):
    """Per right edge: (right, letter, [indexes dropped, in order], left after, length, best after)."""
    seen, left, best, out = set(), 0, 0, []
    for right, ch in enumerate(s):
        drops = []
        while ch in seen:
            seen.remove(s[left])
            drops.append(left)
            left += 1
        seen.add(ch)
        best = max(best, right - left + 1)
        out.append((right, ch, drops, left, right - left + 1, best))
    return out


def jump_trace(s):
    """Per right edge: (right, letter, last seen before (or None), left before, left after, length, best after)."""
    last, left, best, out = {}, 0, 0, []
    for right, ch in enumerate(s):
        before, lb = last.get(ch), left
        if ch in last:
            left = max(left, last[ch] + 1)
        last[ch] = right
        best = max(best, right - left + 1)
        out.append((right, ch, before, lb, left, right - left + 1, best))
    return out


def jump_no_max_trace(s):
    """Same as jump_trace, but left may move backwards."""
    last, left, best, out = {}, 0, 0, []
    for right, ch in enumerate(s):
        before, lb = last.get(ch), left
        if ch in last:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
        out.append((right, ch, before, lb, left, right - left + 1, best))
    return out


# ---------- operation counts for the cost card ----------
def brute_reads(s):
    """Letters looked at: each start reads its run, plus the repeat that stops it."""
    return sum((end - start) + (1 if stop is not None else 0) for start, end, stop in brute_runs_fast(s))


def brute_runs_fast(s):
    """Same runs as brute_runs, but fast: the next repeat is found with last-seen positions."""
    n = len(s)
    nxt = [n] * n
    pos = {}
    for i in range(n - 1, -1, -1):
        nxt[i] = pos.get(s[i], n)
        pos[s[i]] = i
    # the run from start stops at the first index j > start whose previous copy is >= start
    stop = [n] * (n + 1)
    for i in range(n - 1, -1, -1):
        stop[i] = min(stop[i + 1], nxt[i])
    return [(i, stop[i], stop[i] if stop[i] < n else None) for i in range(n)]


def window_moves(s):
    """Right-edge moves plus left-edge moves."""
    return len(s) + sum(len(t[2]) for t in window_trace(s))


def jump_moves(s):
    """The right edge moves once per letter; the left edge jumps for free."""
    return len(s)

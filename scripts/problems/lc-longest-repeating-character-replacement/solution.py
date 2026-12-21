"""Longest Repeating Character Replacement (LeetCode 424). Every rung is its own function.

The code cards show longest_fast line for line; longest_window and longest_fast are the two rungs after the brute force.
"""


def longest_brute(s, k):
    best = 0
    for start in range(len(s)):
        counts = {}
        top = 0
        for end in range(start, len(s)):
            counts[s[end]] = counts.get(s[end], 0) + 1
            top = max(top, counts[s[end]])
            if (end - start + 1) - top <= k:
                best = max(best, end - start + 1)
    return best


def longest_window(s, k):
    counts = {}
    left = 0
    best = 0
    for right in range(len(s)):
        ch = s[right]
        counts[ch] = counts.get(ch, 0) + 1
        while (right - left + 1) - max(counts.values()) > k:
            counts[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best


def longest_fast(s, k):
    counts = {}
    left = 0
    top = 0
    for right in range(len(s)):
        ch = s[right]
        counts[ch] = counts.get(ch, 0) + 1
        top = max(top, counts[ch])
        if (right - left + 1) - top > k:
            counts[s[left]] -= 1
            left += 1
    return len(s) - left


def changes(s, i, j):
    """Letters to change so the stretch s[i..j] (inclusive) is one repeated letter."""
    w = s[i:j + 1]
    return len(w) - max(w.count(c) for c in set(w))


def trace_window(s, k):
    """The steps the first walk shows (longest_window). One entry per letter that comes in:
    (right, left after any shrinking, [left edges visited while shrinking], window length, changes it needs, best so far)."""
    counts, left, best, out = {}, 0, 0, []
    for right in range(len(s)):
        counts[s[right]] = counts.get(s[right], 0) + 1
        lefts = []
        while (right - left + 1) - max(counts.values()) > k:
            counts[s[left]] -= 1
            left += 1
            lefts.append(left)
        size = right - left + 1
        best = max(best, size)
        out.append((right, left, lefts, size, size - max(counts.values()), best))
    return out


def trace_fast(s, k):
    """The steps the second walk shows (longest_fast): (right, left after the step, top record,
    the real top count in the window, window length, slid?)."""
    counts, left, top, out = {}, 0, 0, []
    for right in range(len(s)):
        counts[s[right]] = counts.get(s[right], 0) + 1
        top = max(top, counts[s[right]])
        slid = (right - left + 1) - top > k
        if slid:
            counts[s[left]] -= 1
            left += 1
        out.append((right, left, top, max(counts.values()), right - left + 1, slid))
    return out

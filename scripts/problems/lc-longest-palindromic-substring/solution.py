"""Longest Palindromic Substring: every rung of the ladder.

Each function returns the leftmost longest palindromic substring of s.
"""


def is_palindrome(t):
    left, right = 0, len(t) - 1
    while left < right:
        if t[left] != t[right]:
            return False
        left, right = left + 1, right - 1
    return True


def longest_palindrome_brute(s):
    start, best = 0, 1
    for i in range(len(s)):
        for j in range(i, len(s)):
            if is_palindrome(s[i:j + 1]) and j - i + 1 > best:
                start, best = i, j - i + 1
    return s[start:start + best]


def longest_palindrome_table(s):
    n = len(s)
    pal = [[False] * n for _ in range(n)]
    start, best = 0, 1
    for size in range(1, n + 1):
        for i in range(n - size + 1):
            j = i + size - 1
            if s[i] != s[j]:
                continue
            if size < 3 or pal[i + 1][j - 1]:
                pal[i][j] = True
                if size > best:
                    start, best = i, size
    return s[start:start + best]


def expand(s, left, right):
    while left >= 0 and right < len(s):
        if s[left] != s[right]:
            break
        left, right = left - 1, right + 1
    return left + 1, right - left - 1


def longest_palindrome(s):
    start, best = 0, 1
    for i in range(len(s)):
        for j in (i, i + 1):
            begin, size = expand(s, i, j)
            if size > best:
                start, best = begin, size
    return s[start:start + best]


# ---- helpers the figures and tests use (not shown on any card) ----

def table_trace(s):
    """Cells (i, j) that are palindromes, in the order the table fills (by length, then left to right)."""
    n = len(s)
    pal = [[False] * n for _ in range(n)]
    order = []
    for size in range(1, n + 1):
        for i in range(n - size + 1):
            j = i + size - 1
            ok = s[i] == s[j] and (size < 3 or pal[i + 1][j - 1])
            pal[i][j] = ok
            order.append((i, j, ok))
    return order


def middle_reach(s):
    """For every middle, left to right (letter 0, gap 0-1, letter 1, ...): (start, size) of the palindrome found."""
    out = []
    for i in range(len(s)):
        out.append(expand(s, i, i))
        if i + 1 < len(s):
            out.append(expand(s, i, i + 1))
    return out


def brute_comparisons(n):
    """Worst case (all letters equal): comparisons the plain way makes over all substrings longer than the best so far.
    Counted the simple way: every substring of length L costs L // 2 comparisons."""
    return sum((n - L + 1) * (L // 2) for L in range(1, n + 1))

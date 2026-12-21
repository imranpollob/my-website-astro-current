"""Palindromic Substrings: every rung of the ladder.

Each function returns how many palindromic substrings s has.
Substrings are counted by position, so equal text in two places counts twice.
"""


def is_palindrome(t):
    left, right = 0, len(t) - 1
    while left < right:
        if t[left] != t[right]:
            return False
        left, right = left + 1, right - 1
    return True


def count_brute(s):
    count = 0
    for i in range(len(s)):
        for j in range(i, len(s)):
            if is_palindrome(s[i:j + 1]):
                count += 1
    return count


def count_table(s):
    n = len(s)
    pal = [[False] * n for _ in range(n)]
    count = 0
    for size in range(1, n + 1):
        for i in range(n - size + 1):
            j = i + size - 1
            if s[i] != s[j]:
                continue
            if size < 3 or pal[i + 1][j - 1]:
                pal[i][j] = True
                count += 1
    return count


def expand_count(s, left, right):
    count = 0
    while left >= 0 and right < len(s):
        if s[left] != s[right]:
            break
        count += 1
        left, right = left - 1, right + 1
    return count


def count_substrings(s):
    total = 0
    for i in range(len(s)):
        total += expand_count(s, i, i)
        total += expand_count(s, i, i + 1)
    return total


# ---- helpers the figures and tests use (not shown on any card) ----

def brute_trace(s):
    """Every stretch in the order the plain way tests it: (start, end, is_palindrome)."""
    return [(i, j, is_palindrome(s[i:j + 1])) for i in range(len(s)) for j in range(i, len(s))]


def table_trace(s):
    """(i, j, ok) in the order the table fills: by size, then left to right."""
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


def middle_counts(s):
    """For every middle, left to right (letter 0, gap 0-1, letter 1, ...): how many palindromes it grows."""
    out = []
    for i in range(len(s)):
        out.append(expand_count(s, i, i))
        if i + 1 < len(s):
            out.append(expand_count(s, i, i + 1))
    return out


def expand_trace(s, left, right):
    """The steps one middle takes: list of (left, right, matched). The last entry is the stop (matched False) unless it ran off the string."""
    steps = []
    while left >= 0 and right < len(s):
        ok = s[left] == s[right]
        steps.append((left, right, ok))
        if not ok:
            break
        left, right = left - 1, right + 1
    return steps


def brute_comparisons(n):
    """Worst case, all letters equal: every stretch of length L costs L // 2 comparisons."""
    return sum((n - L + 1) * (L // 2) for L in range(1, n + 1))


def expand_steps(s):
    """Loop passes of the growing way (matches and stops, both counted)."""
    total = 0
    for i in range(len(s)):
        for j in (i, i + 1):
            total += len(expand_trace(s, i, j))
    return total

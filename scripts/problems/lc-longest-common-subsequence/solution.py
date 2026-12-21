"""Longest Common Subsequence (LeetCode 1143): every rung of the short, each a real solution.

Return the length of the longest string of letters that appears, in order but not
necessarily side by side, in both words. Return 0 when they share nothing.
"""


def is_subsequence(small, big):
    """True when `small` can be made from `big` by deleting letters (order kept)."""
    it = iter(big)
    return all(ch in it for ch in small)


def lcs_brute(a, b):
    """The obvious way: try every subsequence of a, keep the longest one that is also in b."""
    best = 0
    for mask in range(1 << len(a)):
        sub = "".join(a[i] for i in range(len(a)) if mask >> i & 1)
        if len(sub) > best and is_subsequence(sub, b):
            best = len(sub)
    return best


def lcs_plain(a, b):
    """Plain recursion on the last letters of the first i and first j letters."""
    def best(i, j):
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return best(i - 1, j - 1) + 1
        return max(best(i - 1, j), best(i, j - 1))

    return best(len(a), len(b))


def lcs_memo(a, b):
    """The same recursion, saving each (i, j) answer the first time."""
    memo = {}

    def best(i, j):
        if i == 0 or j == 0:
            return 0
        if (i, j) not in memo:
            if a[i - 1] == b[j - 1]:
                memo[(i, j)] = best(i - 1, j - 1) + 1
            else:
                memo[(i, j)] = max(best(i - 1, j), best(i, j - 1))
        return memo[(i, j)]

    return best(len(a), len(b))


def longest_common_subsequence(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        up, row = dp[i - 1], dp[i]
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                row[j] = up[j - 1] + 1
            else:
                row[j] = max(up[j], row[j - 1])
    return dp[m][n]


def lcs_rows(a, b):
    """Same table, but only the row above is kept: two rows of n + 1 cells."""
    n = len(b)
    up = [0] * (n + 1)
    for ch in a:
        row = [0] * (n + 1)
        for j in range(1, n + 1):
            if ch == b[j - 1]:
                row[j] = up[j - 1] + 1
            else:
                row[j] = max(up[j], row[j - 1])
        up = row
    return up[n]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table(a, b):
    """The full table, as the code on the code card builds it."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return dp


def all_subsequences(a):
    """Every subsequence of a, in mask order (the empty one first)."""
    return ["".join(a[i] for i in range(len(a)) if mask >> i & 1) for mask in range(1 << len(a))]


def plain_calls(a, b):
    """How many times the plain recursion calls best(i, j), for each (i, j)."""
    count = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]

    def best(i, j):
        count[i][j] += 1
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return best(i - 1, j - 1) + 1
        return max(best(i - 1, j), best(i, j - 1))

    best(len(a), len(b))
    return count


def memo_order(a, b):
    """The order the memoised version saves cells, how many calls it makes, and the memo."""
    memo, order, calls = {}, [], [0]

    def best(i, j):
        calls[0] += 1
        if i == 0 or j == 0:
            return 0
        if (i, j) not in memo:
            if a[i - 1] == b[j - 1]:
                memo[(i, j)] = best(i - 1, j - 1) + 1
            else:
                memo[(i, j)] = max(best(i - 1, j), best(i, j - 1))
            order.append((i, j))
        return memo[(i, j)]

    best(len(a), len(b))
    return order, calls[0], memo


def mismatch_calls(m, n):
    """Calls the plain recursion makes when no letters match at all (the worst case)."""
    calls = [[1] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            calls[i][j] = 1 + calls[i - 1][j] + calls[i][j - 1]
    return calls[m][n]

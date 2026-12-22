"""Distinct Subsequences (LeetCode 115): every rung of the short, each a real solution.

Count the ways to delete letters from s so that what is left spells t. Two ways
differ when they keep different positions of s, even though the word left is the same.
Upper and lower case letters are different letters.
"""
from itertools import combinations


def num_distinct_picks(s, t):
    """The obvious way: try every choice of len(t) positions, in order."""
    count = 0
    for picks in combinations(range(len(s)), len(t)):
        if all(s[p] == ch for p, ch in zip(picks, t)):
            count += 1
    return count


def num_distinct_plain(s, t):
    """Plain recursion: settle the last letter of the first i letters of s."""
    def count(i, j):  # ways to make the first j letters of t from the first i of s
        if j == 0:
            return 1
        if i < j:
            return 0
        total = count(i - 1, j)  # skip the last letter
        if s[i - 1] == t[j - 1]:
            total += count(i - 1, j - 1)  # use it
        return total

    return count(len(s), len(t))


def num_distinct_memo(s, t):
    """The same recursion, saving each (i, j) answer the first time."""
    memo = {}

    def count(i, j):
        if j == 0:
            return 1
        if i < j:
            return 0
        if (i, j) not in memo:
            total = count(i - 1, j)
            if s[i - 1] == t[j - 1]:
                total += count(i - 1, j - 1)
            memo[i, j] = total
        return memo[i, j]

    return count(len(s), len(t))


def num_distinct_grid(s, t):
    """Bottom up: one row per letter of s, one column per letter of t, plus the empty ones."""
    grid = [[1] + [0] * len(t)]
    for ch in s:
        above = grid[-1]
        row = above.copy()
        for j in range(1, len(t) + 1):
            if t[j - 1] == ch:
                row[j] += above[j - 1]
        grid.append(row)
    return grid[-1][-1]


def num_distinct(s, t):
    ways = [1] + [0] * len(t)
    for ch in s:
        for j in range(len(t), 0, -1):
            if t[j - 1] == ch:
                ways[j] += ways[j - 1]
    return ways[len(t)]


def num_distinct_wrong_way(s, t):
    """The mistake: left to right, so one letter of s can fill two places of t."""
    ways = [1] + [0] * len(t)
    for ch in s:
        for j in range(1, len(t) + 1):
            if t[j - 1] == ch:
                ways[j] += ways[j - 1]
    return ways[len(t)]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table(s, t):
    """Every row of the grid: before any letter of s, then after each letter."""
    m, n = len(s), len(t)
    dp = [[1] + [0] * n for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j] + (dp[i - 1][j - 1] if s[i - 1] == t[j - 1] else 0)
    return dp


def picks_of(s, t):
    """Every way, as the tuple of kept positions (counted from 0)."""
    return [p for p in combinations(range(len(s)), len(t)) if "".join(s[k] for k in p) == t]


def one_row_steps(s, t, order="right"):
    """Every write the one-row version makes, as (index of s, j, new value), and the row after each letter."""
    ways, writes, rows = [1] + [0] * len(t), [], []
    js = range(len(t), 0, -1) if order == "right" else range(1, len(t) + 1)
    for i, ch in enumerate(s):
        for j in js:
            if t[j - 1] == ch:
                ways[j] += ways[j - 1]
                writes.append((i, j, ways[j]))
        rows.append(ways.copy())
    return writes, rows


def plain_calls(s, t):
    """Every call count(i, j) the plain recursion makes, in call order."""
    order = []

    def count(i, j):
        order.append((i, j))
        if j == 0:
            return 1
        if i < j:
            return 0
        total = count(i - 1, j)
        if s[i - 1] == t[j - 1]:
            total += count(i - 1, j - 1)
        return total

    count(len(s), len(t))
    return order


def count_calls(s, t):
    """len(plain_calls(s, t)) by recurrence, for inputs too big to run."""
    n = len(t)
    prev = [1] * (n + 1)
    for i in range(1, len(s) + 1):
        row = [1] * (n + 1)
        for j in range(1, min(i, n) + 1):
            row[j] = 1 + prev[j] + (prev[j - 1] if s[i - 1] == t[j - 1] else 0)
        prev = row
    return prev[n]

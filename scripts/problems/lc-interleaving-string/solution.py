"""Interleaving String (LeetCode 97): every rung of the short, each a real solution.

Can s3 be woven from s1 and s2, using all of both, with each string's letters
kept in their own order? Return True or False.
"""
from itertools import combinations


def interleave_brute(s1, s2, s3):
    """The obvious way: choose which places of s3 belong to s1, and check each choice."""
    if len(s1) + len(s2) != len(s3):
        return False
    for places in combinations(range(len(s3)), len(s1)):
        mine = "".join(s3[k] for k in places)
        rest = "".join(c for k, c in enumerate(s3) if k not in places)
        if mine == s1 and rest == s2:
            return True
    return False


def interleave_plain(s1, s2, s3):
    """Only take a letter that fits: build s3 from the front, and back up when stuck."""
    if len(s1) + len(s2) != len(s3):
        return False

    def go(i, j):
        k = i + j
        if k == len(s3):
            return True
        if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):
            return True
        return j < len(s2) and s2[j] == s3[k] and go(i, j + 1)

    return go(0, 0)


def interleave_memo(s1, s2, s3):
    """The same search, but remember each pair (i, j) already tried."""
    if len(s1) + len(s2) != len(s3):
        return False
    tried = set()

    def go(i, j):
        k = i + j
        if k == len(s3):
            return True
        if (i, j) in tried:
            return False
        tried.add((i, j))
        if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):
            return True
        return j < len(s2) and s2[j] == s3[k] and go(i, j + 1)

    return go(0, 0)


def interleave_table(s1, s2, s3):
    """Bottom up: reach[i][j] says the first i and j letters build the first i + j of s3."""
    if len(s1) + len(s2) != len(s3):
        return False
    return reach_table(s1, s2, s3)[len(s1)][len(s2)]


def is_interleave(s1, s2, s3):
    if len(s1) + len(s2) != len(s3):
        return False
    row = [False] * (len(s2) + 1)
    for i in range(len(s1) + 1):
        for j in range(len(s2) + 1):
            k = i + j - 1
            up = (i > 0 and row[j]
                and s1[i-1] == s3[k])
            left = (j > 0 and row[j-1]
                and s2[j-1] == s3[k])
            row[j] = up or left or k < 0
    return row[-1]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def reach_table(s1, s2, s3):
    """The full table of yes/no cells."""
    m, n = len(s1), len(s2)
    reach = [[False] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        for j in range(n + 1):
            k = i + j - 1
            up = i > 0 and reach[i - 1][j] and s1[i - 1] == s3[k]
            left = j > 0 and reach[i][j - 1] and s2[j - 1] == s3[k]
            reach[i][j] = up or left or k < 0
    return reach


def row_history(s1, s2, s3):
    """The single row after each pass of the outer loop, as is_interleave builds it."""
    row = [False] * (len(s2) + 1)
    out = []
    for i in range(len(s1) + 1):
        for j in range(len(s2) + 1):
            k = i + j - 1
            up = i > 0 and row[j] and s1[i - 1] == s3[k]
            left = j > 0 and row[j - 1] and s2[j - 1] == s3[k]
            row[j] = up or left or k < 0
        out.append(list(row))
    return out


def plain_trace(s1, s2, s3):
    """What interleave_plain does, as events: ("at", i, j), ("dead", i, j), ("done", i, j)."""
    events = []

    def go(i, j):
        events.append(("at", i, j))
        k = i + j
        if k == len(s3):
            events.append(("done", i, j))
            return True
        if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):
            return True
        if j < len(s2) and s2[j] == s3[k] and go(i, j + 1):
            return True
        events.append(("dead", i, j))
        return False

    if len(s1) + len(s2) == len(s3):
        go(0, 0)
    return events


def plain_calls(s1, s2, s3):
    return sum(1 for e in plain_trace(s1, s2, s3) if e[0] == "at")


def same_letter_calls(n):
    """Calls the plain search makes on "o" * n twice against "o" * (2n - 1) + "x".

    Every route runs on until the last letter. Counted by a recurrence, so n = 100 works.
    """
    calls = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n, -1, -1):
        for j in range(n, -1, -1):
            if i + j == 2 * n:
                continue
            total = 1
            if i + j < 2 * n - 1:   # the last letter of the target is "x": nothing matches it
                total += (calls[i + 1][j] if i < n else 0) + (calls[i][j + 1] if j < n else 0)
            calls[i][j] = total
    return calls[0][0]

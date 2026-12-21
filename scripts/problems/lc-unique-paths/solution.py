"""Unique Paths (LeetCode 62): every rung of the short, each a real solution.

A robot starts in the top left cell of a grid with m rows and n columns. Each move goes one
cell right or one cell down. Count the different paths to the bottom right cell.
"""
from math import comb


def paths_plain(m, n):
    def count(r, c):
        if r == 0 or c == 0:
            return 1
        return count(r - 1, c) + count(r, c - 1)

    return count(m - 1, n - 1)


def paths_memo(m, n):
    memo = {}

    def count(r, c):
        if r == 0 or c == 0:
            return 1
        if (r, c) not in memo:
            memo[(r, c)] = count(r - 1, c) + count(r, c - 1)
        return memo[(r, c)]

    return count(m - 1, n - 1)


def paths_table(m, n):
    grid = [[1] * n for _ in range(m)]
    for r in range(1, m):
        for c in range(1, n):
            grid[r][c] = grid[r - 1][c] + grid[r][c - 1]
    return grid[m - 1][n - 1]


def unique_paths(m, n):
    row = [1] * n
    for _ in range(m - 1):
        for c in range(1, n):
            row[c] += row[c - 1]
    return row[n - 1]


def paths_comb(m, n):
    return comb(m + n - 2, m - 1)


# ---------- helpers for the figures and tests (not shown on cards) ----------

def all_paths(m, n):
    """Every path as a string of moves, R for right and D for down, in the order a right-first
    search finds them."""
    if m == 1 and n == 1:
        return [""]
    out = []
    if n > 1:
        out += ["R" + rest for rest in all_paths(m, n - 1)]
    if m > 1:
        out += ["D" + rest for rest in all_paths(m - 1, n)]
    return out


def table_trace(m, n):
    """The filled table, and for each cell with r >= 1 and c >= 1 the pair it reads:
    (above, left) as (row, col) positions."""
    grid = [[1] * n for _ in range(m)]
    reads = {}
    for r in range(1, m):
        for c in range(1, n):
            reads[(r, c)] = ((r - 1, c), (r, c - 1))
            grid[r][c] = grid[r - 1][c] + grid[r][c - 1]
    return grid, reads


def row_trace(m, n):
    """The single row after each pass of unique_paths, starting with the all-ones row."""
    row = [1] * n
    rows = [list(row)]
    for _ in range(m - 1):
        for c in range(1, n):
            row[c] += row[c - 1]
        rows.append(list(row))
    return rows


def row_updates(m, n):
    """Every in-place update of unique_paths in order: (pass, c, old value, left value, new value)."""
    row = [1] * n
    out = []
    for p in range(1, m):
        for c in range(1, n):
            old, left = row[c], row[c - 1]
            row[c] += row[c - 1]
            out.append((p, c, old, left, row[c]))
    return out


def plain_calls_grid(m, n):
    """How many times paths_plain asks about each cell: calls[r][c]."""
    calls = [[0] * n for _ in range(m)]

    def count(r, c):
        calls[r][c] += 1
        if r == 0 or c == 0:
            return 1
        return count(r - 1, c) + count(r, c - 1)

    count(m - 1, n - 1)
    return calls


def plain_calls_total(m, n):
    """Total calls of paths_plain without running it: every call is a leaf or has two children,
    so calls = 2 * paths - 1."""
    return 2 * paths_comb(m, n) - 1


def memo_calls(m, n):
    calls = 0
    memo = {}

    def count(r, c):
        nonlocal calls
        calls += 1
        if r == 0 or c == 0:
            return 1
        if (r, c) not in memo:
            memo[(r, c)] = count(r - 1, c) + count(r, c - 1)
        return memo[(r, c)]

    count(m - 1, n - 1)
    return calls


def row_off_by_one(m, n):
    """The watch-out bug: the inner loop starts at 0, so row[0] += row[-1] reads the last cell."""
    row = [1] * n
    for _ in range(m - 1):
        for c in range(n):
            row[c] += row[c - 1]
    return row[n - 1]

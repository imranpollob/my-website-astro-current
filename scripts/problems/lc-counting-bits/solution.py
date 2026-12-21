"""Counting Bits (LeetCode 338): every rung of the short, each a real solution.

For each i from 0 to n, count the ones in the binary form of i, and return all n + 1 counts.
"""


def count_from_scratch(n):
    ans = []
    for i in range(n + 1):
        ones = 0
        x = i
        while x:
            ones += x & 1
            x >>= 1
        ans.append(ones)
    return ans


def count_bits(n):
    ans = [0] * (n + 1)
    for i in range(1, n + 1):
        ans[i] = ans[i >> 1] + (i & 1)
    return ans


# ---------- helpers for the figures and tests (not shown on cards) ----------

def count_no_parens(n):
    """The watch-out bug: + binds tighter than &, so this is (ans[i >> 1] + i) & 1."""
    ans = [0] * (n + 1)
    for i in range(1, n + 1):
        ans[i] = ans[i >> 1] + i & 1
    return ans


def peel_trace(i):
    """The from-scratch loop on one number: (x, last bit, ones so far, next x) for each pass."""
    steps = []
    ones, x = 0, i
    while x:
        bit = x & 1
        ones += bit
        steps.append((x, bit, ones, x >> 1))
        x >>= 1
    return steps


def peel_steps(i):
    """How many passes the from-scratch loop makes for i."""
    return len(peel_trace(i))


def peel_total(n):
    """Total passes of count_from_scratch(n)."""
    return sum(peel_steps(i) for i in range(n + 1))


def table_trace(n):
    """For each i from 1 to n, what count_bits reads and writes: (i, half, last bit, ans[half], ans[i])."""
    ans = [0] * (n + 1)
    rows = []
    for i in range(1, n + 1):
        half, bit = i >> 1, i & 1
        ans[i] = ans[half] + bit
        rows.append((i, half, bit, ans[half], ans[i]))
    return rows

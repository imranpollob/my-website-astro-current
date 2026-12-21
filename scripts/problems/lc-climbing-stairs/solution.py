"""Climbing Stairs (LeetCode 70): every rung of the short, each a real solution.

Count the distinct ways to climb n stairs when each move climbs one or two stairs.
The ground is stair 0, and there is one way to stand on it: do nothing.
"""


def climb_plain(n):
    if n <= 1:
        return 1
    return climb_plain(n - 1) + climb_plain(n - 2)


def climb_memo(n, memo=None):
    memo = {} if memo is None else memo
    if n <= 1:
        return 1
    if n not in memo:
        memo[n] = climb_memo(n - 1, memo) + climb_memo(n - 2, memo)
    return memo[n]


def climb_table(n):
    ways = [1] * (n + 1)
    for i in range(2, n + 1):
        ways[i] = ways[i - 1] + ways[i - 2]
    return ways[n]


def climb_stairs(n):
    prev, cur = 1, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur


# ---------- helpers for the figures and tests (not shown on cards) ----------

def all_ways(n):
    """Every way to climb n stairs, as a list of moves such as [1, 2, 1], in the order
    the figure lists them (a one first, then a two, at each stair)."""
    if n == 0:
        return [[]]
    out = []
    for first in (1, 2):
        if first <= n:
            out += [[first] + rest for rest in all_ways(n - first)]
    return out


def table_trace(n):
    """ways[0..n] filled the way the table rung fills it, and for each stair i >= 2
    the pair of cells it reads, (i - 1, i - 2)."""
    ways = [1] * (n + 1)
    reads = {}
    for i in range(2, n + 1):
        reads[i] = (i - 1, i - 2)
        ways[i] = ways[i - 1] + ways[i - 2]
    return ways, reads


def two_trace(n):
    """(prev, cur) after each loop step of climb_stairs, starting with (1, 1)."""
    prev, cur = 1, 1
    steps = [(prev, cur)]
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
        steps.append((prev, cur))
    return steps


def plain_calls(n):
    """How many times climb_plain(n) calls climb_plain(k), for each k from 0 to n."""
    count = [0] * (n + 1)

    def go(k):
        count[k] += 1
        if k <= 1:
            return 1
        return go(k - 1) + go(k - 2)

    go(n)
    return count


def plain_calls_total(n):
    """Total calls of climb_plain(n) without running it: calls(k) = 1 + calls(k-1) + calls(k-2)."""
    calls = [1, 1]
    for k in range(2, n + 1):
        calls.append(1 + calls[k - 1] + calls[k - 2])
    return calls[n]


def climb_off_by_one(n):
    """The watch-out bug: the loop runs n times instead of n - 1."""
    prev, cur = 1, 1
    for _ in range(n):
        prev, cur = cur, prev + cur
    return cur

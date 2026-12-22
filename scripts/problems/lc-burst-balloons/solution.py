"""Burst Balloons (LeetCode 312): every rung of the short, each a real solution.

Bursting a balloon pays left neighbour * itself * right neighbour, and a missing
neighbour counts as 1. Return the most coins you can earn by bursting them all.
"""
from functools import lru_cache


def max_coins_smallest_first(nums):
    """The shortcut on the obvious-way card: pop the smallest number first. Wrong in general."""
    row, coins = list(nums), 0
    while row:
        i = row.index(min(row))
        coins += pop_pay(row, i)
        row.pop(i)
    return coins


def max_coins_orders(nums):
    """Try every balloon as the next pop, then ask again for the row that is left."""
    if not nums:
        return 0
    best = 0
    for i in range(len(nums)):
        rest = nums[:i] + nums[i + 1:]
        best = max(best, pop_pay(nums, i) + max_coins_orders(rest))
    return best


def max_coins_leftovers(nums):
    """The same choice, but the answer for each leftover row is saved."""
    @lru_cache(maxsize=None)
    def solve(row):
        if not row:
            return 0
        return max(pop_pay(row, i) + solve(row[:i] + row[i + 1:]) for i in range(len(row)))

    return solve(tuple(nums))


def max_coins_gaps(nums):
    """Pick the last pop of each gap, from the top down (a cross-check, not on a card)."""
    v = [1] + nums + [1]

    @lru_cache(maxsize=None)
    def solve(l, r):
        return max((solve(l, k) + v[l] * v[k] * v[r] + solve(k, r) for k in range(l + 1, r)), default=0)

    return solve(0, len(v) - 1)


def max_coins(nums):
    v = [1] + nums + [1]
    n = len(v)
    dp = [[0] * n for _ in range(n)]
    for width in range(2, n):
        for l in range(n - width):
            r = l + width
            for k in range(l + 1, r):
                pay = v[l] * v[k] * v[r]
                total = dp[l][k] + pay + dp[k][r]
                dp[l][r] = max(dp[l][r], total)
    return dp[0][n - 1]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def pop_pay(row, i):
    left = row[i - 1] if i > 0 else 1
    right = row[i + 1] if i + 1 < len(row) else 1
    return left * row[i] * right


def play(nums, order):
    """Pop the balloons in this order (indexes into nums); return what each pop pays."""
    left, pays = list(range(len(nums))), []
    for i in order:
        p = left.index(i)
        pays.append(pop_pay([nums[j] for j in left], p))
        left.pop(p)
    assert not left
    return pays


def smallest_first_order(nums):
    left, order = list(range(len(nums))), []
    while left:
        i = min(left, key=lambda j: nums[j])
        order.append(i)
        left.remove(i)
    return order


def gap_trace(nums):
    """Every gap (l, r) in the order the loops fill it: its options {k: (left, pay, right, total)}."""
    v = [1] + nums + [1]
    n = len(v)
    dp = {(i, j): 0 for i in range(n) for j in range(i, n) if j - i < 2}
    steps = []
    for width in range(2, n):
        for l in range(n - width):
            r = l + width
            opts = {k: (dp[l, k], v[l] * v[k] * v[r], dp[k, r], dp[l, k] + v[l] * v[k] * v[r] + dp[k, r])
                    for k in range(l + 1, r)}
            dp[l, r] = max(o[3] for o in opts.values())
            steps.append(((l, r), opts, dp[l, r], [k for k in opts if opts[k][3] == dp[l, r]]))
    return dp, steps


def real_order(nums):
    """Read the saved last pops back into an order to pop in, as indexes into nums."""
    last = {gap: ks[0] for gap, _, _, ks in gap_trace(nums)[1]}

    def pops(l, r):
        if (l, r) not in last:
            return []
        k = last[l, r]
        return pops(l, k) + pops(k, r) + [k - 1]

    return pops(0, len(nums) + 1)


def next_door_bug(nums):
    """The watch-out card: pays with the numbers next door instead of the gap's walls."""
    v = [1] + nums + [1]
    n = len(v)
    dp = [[0] * n for _ in range(n)]
    for width in range(2, n):
        for l in range(n - width):
            r = l + width
            for k in range(l + 1, r):
                pay = v[k - 1] * v[k] * v[k + 1]
                dp[l][r] = max(dp[l][r], dp[l][k] + pay + dp[k][r])
    return dp[0][n - 1]


def order_calls(n):
    """How many rows the plain version asks about, with n balloons (counting the first and the empty ones)."""
    calls = 1
    for k in range(1, n + 1):
        calls = 1 + k * calls
    return calls


def leftover_tries(n):
    """Next pops tried when each leftover row is solved once: every row, times its balloons."""
    return n * 2 ** (n - 1)


def gap_tries(n):
    """Last pops tried by the three loops."""
    return n * (n + 1) * (n + 2) // 6

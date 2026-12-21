"""Coin Change (LeetCode 322): every rung of the short, each a real solution.

Return the fewest coins that make `amount` exactly, with unlimited coins of each
value, or -1 when no mix works.
"""
INF = float("inf")


def coin_change_greedy(coins, amount):
    """The shortcut on the obvious-way card: biggest coin first. Wrong in general."""
    count = 0
    for coin in sorted(coins, reverse=True):
        count += amount // coin
        amount %= coin
    return count if amount == 0 else -1


def coin_change_plain(coins, amount):
    def fewest(a):
        if a == 0:
            return 0
        best = INF
        for c in coins:
            if c <= a:
                best = min(best, fewest(a - c) + 1)
        return best

    answer = fewest(amount)
    return -1 if answer == INF else answer


def coin_change_memo(coins, amount):
    memo = {0: 0}

    def fewest(a):
        if a not in memo:
            best = INF
            for c in coins:
                if c <= a:
                    best = min(best, fewest(a - c) + 1)
            memo[a] = best
        return memo[a]

    answer = fewest(amount)
    return -1 if answer == INF else answer


def coin_change(coins, amount):
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)
    if dp[amount] == INF:
        return -1
    return dp[amount]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table_trace(coins, amount):
    """The row after each amount, and for each amount the reads (coin, read cell, candidate)
    and the coin that set the cell (the first coin with the smallest count, as min() keeps it)."""
    dp = [0] + [INF] * amount
    steps = []
    for a in range(1, amount + 1):
        reads, winner = [], None
        for c in coins:
            if c <= a:
                cand = dp[a - c] + 1
                reads.append((c, a - c, cand))
                if cand < dp[a]:
                    dp[a], winner = cand, c
        steps.append((a, reads, winner, dp[a]))
    return dp, steps


def plain_calls(coins, amount):
    """How many times the plain recursion calls fewest(a), for each a."""
    count = [0] * (amount + 1)

    def fewest(a):
        count[a] += 1
        if a == 0:
            return 0
        best = INF
        for c in coins:
            if c <= a:
                best = min(best, fewest(a - c) + 1)
        return best

    fewest(amount)
    return count


def memo_order(coins, amount):
    """The order the memoised version saves amounts, how many calls it makes, the memo,
    and the lookups: (caller, amount) for every call answered straight from the memo."""
    memo, order, calls, lookups = {0: 0}, [], [0], []

    def fewest(a, caller=None):
        calls[0] += 1
        if a in memo and caller is not None:
            lookups.append((caller, a))
        if a not in memo:
            best = INF
            for c in coins:
                if c <= a:
                    best = min(best, fewest(a - c, a) + 1)
            memo[a] = best
            order.append(a)
        return memo[a]

    fewest(amount)
    return order, calls[0], memo, lookups

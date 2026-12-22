"""Coin Change II (LeetCode 518): every rung of the short, each a real solution.

Count the different mixes of coins that make `amount` exactly, with unlimited
coins of each value. The order of the coins does not matter. No mix gives 0, and
an amount of 0 has one mix: no coins at all.
"""


def change_plain(amount, coins):
    def ways(n, a):  # mixes of a that use only the first n coins
        if a == 0:
            return 1
        if n == 0:
            return 0
        coin = coins[n - 1]
        total = ways(n - 1, a)  # never use this coin
        if coin <= a:
            total += ways(n, a - coin)  # use it once more
        return total

    return ways(len(coins), amount)


def change_memo(amount, coins):
    memo = {}

    def ways(n, a):
        if a == 0:
            return 1
        if n == 0:
            return 0
        if (n, a) not in memo:
            coin = coins[n - 1]
            total = ways(n - 1, a)
            if coin <= a:
                total += ways(n, a - coin)
            memo[n, a] = total
        return memo[n, a]

    return ways(len(coins), amount)


def change_table(amount, coins):
    table = [[1] + [0] * amount]
    for coin in coins:
        row = table[-1].copy()
        for a in range(coin, amount + 1):
            row[a] += row[a - coin]
        table.append(row)
    return table[-1][amount]


def change(amount, coins):
    dp = [1] + [0] * amount
    for coin in coins:
        for a in range(coin, amount + 1):
            dp[a] += dp[a - coin]
    return dp[amount]


def count_orders(amount, coins):
    """The mistake: loops swapped. It counts every order as a new way."""
    dp = [1] + [0] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                dp[a] += dp[a - coin]
    return dp[amount]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table_rows(amount, coins):
    """Every row of the table: before any coin, then after each coin."""
    rows = [[1] + [0] * amount]
    for coin in coins:
        row = rows[-1].copy()
        for a in range(coin, amount + 1):
            row[a] += row[a - coin]
        rows.append(row)
    return rows


def plain_calls(amount, coins):
    """Every call ways(n, a) the plain recursion makes, in call order."""
    order = []

    def ways(n, a):
        order.append((n, a))
        if a == 0:
            return 1
        if n == 0:
            return 0
        coin = coins[n - 1]
        total = ways(n - 1, a)
        if coin <= a:
            total += ways(n, a - coin)
        return total

    ways(len(coins), amount)
    return order


def count_calls(amount, coins):
    """len(plain_calls(...)) by recurrence, for amounts too big to run."""
    calls = [1] * (amount + 1)  # with no coins, each call ends at once
    for coin in coins:
        row = [1] * (amount + 1)
        for a in range(1, amount + 1):
            row[a] = 1 + calls[a] + (row[a - coin] if coin <= a else 0)
        calls = row
    return calls[amount]


def mixes(amount, coins):
    """Every mix as a list of coins, found by trying each count of each coin."""
    if not coins:
        return [[]] if amount == 0 else []
    head, rest = coins[0], coins[1:]
    out = []
    for k in range(amount // head + 1):
        out += [[head] * k + tail for tail in mixes(amount - k * head, rest)]
    return out


def orders(amount, coins):
    """Every ordered way to pay, as a list of coins."""
    if amount == 0:
        return [[]]
    return [[c] + tail for c in coins if c <= amount for tail in orders(amount - c, coins)]

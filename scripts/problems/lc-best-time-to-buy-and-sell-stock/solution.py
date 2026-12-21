"""Best Time to Buy and Sell Stock (LeetCode 121): every rung as its own function."""


def max_profit_pairs(prices):
    """The obvious way: try every buy day with every later sell day."""
    best = 0
    for buy in range(len(prices)):
        for sell in range(buy + 1, len(prices)):
            best = max(best, prices[sell] - prices[buy])
    return best


def max_profit(prices):
    left = 0
    best = 0
    for right in range(1, len(prices)):
        profit = prices[right] - prices[left]
        if profit < 0:
            left = right
        else:
            best = max(best, profit)
    return best


def trace_pairs(prices):
    """Every pair the obvious way measures, in order: (buy day, sell day, profit). Days count from zero."""
    return [(i, j, prices[j] - prices[i]) for i in range(len(prices)) for j in range(i + 1, len(prices))]


def trace_window(prices):
    """One event per sell day: (right, left before the step, kind, profit or None, left after, best after)."""
    left, best, events = 0, 0, []
    for right in range(1, len(prices)):
        if prices[right] < prices[left]:
            events.append((right, left, "jump", None, right, best))
            left = right
        else:
            best = max(best, prices[right] - prices[left])
            events.append((right, left, "profit", prices[right] - prices[left], left, best))
    return events


def max_profit_gap(prices):
    """The bug: biggest price minus smallest price. It can sell before it buys."""
    return max(prices) - min(prices)

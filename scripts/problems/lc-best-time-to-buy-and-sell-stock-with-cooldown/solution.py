"""LeetCode 309: the most profit from any number of trades, resting one day after every sale.

Each day ends in one of three situations:
    hold  you own a share
    sold  you sold today, so tomorrow you must rest
    free  you own nothing and may buy tomorrow
"""
from collections import Counter

FREE, HOLD, SOLD = "free", "hold", "sold"


# Rung 1: try every choice on every day.
def best_from(prices, day, state):
    """The most money still to be made from `day` on, starting in `state`."""
    if day == len(prices):
        return 0
    price = prices[day]
    if state == SOLD:
        return best_from(prices, day + 1, FREE)
    wait = best_from(prices, day + 1, state)
    if state == FREE:
        return max(wait, best_from(prices, day + 1, HOLD) - price)
    return max(wait, best_from(prices, day + 1, SOLD) + price)


def max_profit_plain(prices):
    return best_from(prices, 0, FREE)


# Rung 2: keep the richest way into each situation, day by day.
def max_profit_table(prices):
    return max(table_trace(prices)[-1][1:])


def table_trace(prices):
    """One row (hold, sold, free) before day one, then one after each day."""
    none = float("-inf")
    rows = [(none, none, 0)]
    for price in prices:
        hold, sold, free = rows[-1]
        rows.append((max(hold, free - price), hold + price, max(free, sold)))
    return rows


# Rung 3: only yesterday's three numbers are ever read.
def max_profit(prices):
    hold = sold = float("-inf")
    free = 0
    for price in prices:
        hold, sold, free = (
            max(hold, free - price),
            hold + price,
            max(free, sold),
        )
    return max(sold, free)


# The slip: three separate lines, so free reads today's sale and the rest day is lost.
def max_profit_one_at_a_time(prices):
    hold = sold = float("-inf")
    free = 0
    for price in prices:
        hold = max(hold, free - price)
        sold = hold + price
        free = max(free, sold)
    return max(sold, free)


# A simple rule that is not enough: buy before a rise, sell before a fall.
def buy_dips_sell_peaks(prices):
    """Returns (profit, [(buy_index, sell_index), ...])."""
    profit, trades, bought, resting = 0, [], None, False
    for i, price in enumerate(prices):
        nxt = prices[i + 1] if i + 1 < len(prices) else None
        if resting:
            resting = False
            continue
        if bought is None:
            if nxt is not None and nxt > price:
                bought = i
        elif nxt is None or nxt < price:
            profit += price - prices[bought]
            trades.append((bought, i))
            bought, resting = None, True
    return profit, trades


def best_plan(prices):
    """One best plan, read back from the table: the situation at the end of every day."""
    rows = table_trace(prices)
    state = SOLD if rows[-1][1] > rows[-1][2] else FREE
    path = [state]
    for day in range(len(prices), 0, -1):
        price = prices[day - 1]
        hold, sold, free = rows[day - 1]
        if state == SOLD:
            state = HOLD
        elif state == HOLD:
            state = HOLD if hold >= free - price else FREE
        else:
            state = FREE if free >= sold else SOLD
        path.append(state)
    return path[::-1]


def ask_counts(n):
    """How often the plain recursion asks for each (day, state), for n days."""
    level = Counter({FREE: 1})
    out = [level]
    for _ in range(n):
        nxt = Counter()
        nxt[FREE] = level[FREE] + level[SOLD]
        nxt[HOLD] = level[FREE] + level[HOLD]
        nxt[SOLD] = level[HOLD]
        level = nxt
        out.append(level)
    return out


def plain_calls_total(n):
    """Calls the plain recursion makes for n days, without running it."""
    return sum(sum(level.values()) for level in ask_counts(n))


def plan_tree(prices, depth):
    """The tree of choices for the first `depth` days: levels of (state, money, parent index, move)."""
    levels = [[(FREE, 0, None, "")]]
    for price in prices[:depth]:
        nxt = []
        for k, (state, money, _, _) in enumerate(levels[-1]):
            if state == FREE:
                nxt += [(FREE, money, k, "wait"), (HOLD, money - price, k, "buy")]
            elif state == HOLD:
                nxt += [(HOLD, money, k, "wait"), (SOLD, money + price, k, "sell")]
            else:
                nxt.append((FREE, money, k, "rest"))
        levels.append(nxt)
    return levels

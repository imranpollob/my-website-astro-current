"""Min Cost Climbing Stairs (LeetCode 746): every rung of the short, each a real solution.

cost[i] is the price of leaving stair i, after which you climb one or two stairs.
You may start on stair 0 or stair 1. The top is position len(cost), one past the last stair.
Return the cheapest total that reaches the top.
"""


def min_cost_plain(cost):
    def arrive(i):
        if i <= 1:
            return 0
        return min(arrive(i - 1) + cost[i - 1],
                   arrive(i - 2) + cost[i - 2])
    return arrive(len(cost))


def min_cost_table(cost):
    n = len(cost)
    best = [0] * (n + 1)
    for i in range(2, n + 1):
        best[i] = min(best[i - 1] + cost[i - 1],
                      best[i - 2] + cost[i - 2])
    return best[n]


def min_cost(cost):
    prev, cur = 0, 0
    for i in range(2, len(cost) + 1):
        one = cur + cost[i - 1]
        two = prev + cost[i - 2]
        prev, cur = cur, min(one, two)
    return cur


# ---------- helpers for the figures and tests (not shown on cards) ----------

def all_routes(n):
    """Every route up a staircase of n stairs, as the list of stairs stood on."""
    def go(i):
        if i == n:
            return [[]]
        out = []
        for size in (1, 2):
            if i + size <= n:
                out += [[i] + rest for rest in go(i + size)]
        return out
    return go(0) + go(1)


def route_count(n):
    """len(all_routes(n)) without listing them."""
    a, b = 0, 1          # routes from position n + 1, from position n
    ways = [1]
    for _ in range(n):
        a, b = b, a + b
        ways.append(b)
    return ways[n] + ways[n - 1]


def table_trace(cost):
    """best[0..n], and for each i >= 2 the two candidates (from i - 1, from i - 2)."""
    n = len(cost)
    best = [0] * (n + 1)
    tries = {}
    for i in range(2, n + 1):
        tries[i] = (best[i - 1] + cost[i - 1], best[i - 2] + cost[i - 2])
        best[i] = min(tries[i])
    return best, tries


def best_route(cost):
    """One cheapest route, found by following the winning candidate back from the top."""
    _, tries = table_trace(cost)
    i = len(cost)
    path = [i]
    while i > 1:
        one, two = tries[i]
        i -= 1 if one < two else 2
        path.append(i)
    return path[::-1]


def two_trace(cost):
    """(prev, cur) after each loop step of min_cost, starting with (0, 0)."""
    prev, cur = 0, 0
    steps = [(prev, cur)]
    for i in range(2, len(cost) + 1):
        prev, cur = cur, min(cur + cost[i - 1], prev + cost[i - 2])
        steps.append((prev, cur))
    return steps


def plain_calls(n):
    """How many times arrive(k) is called by min_cost_plain on n stairs, for k from 0 to n."""
    count = [0] * (n + 1)

    def go(k):
        count[k] += 1
        if k > 1:
            go(k - 1)
            go(k - 2)

    go(n)
    return count


def plain_calls_total(n):
    """Total calls of arrive for n stairs, without running it."""
    calls = [1, 1]
    for k in range(2, n + 1):
        calls.append(1 + calls[k - 1] + calls[k - 2])
    return calls[n]


def greedy_route(cost):
    """The tempting shortcut: start on the cheaper bottom stair, then always climb to the
    cheaper of the next two places. The top costs nothing. Returns (total, path)."""
    n = len(cost)

    def price(k):
        return cost[k] if k < n else 0

    i = 0 if cost[0] <= cost[1] else 1
    total, path = 0, [i]
    while i < n:
        total += cost[i]
        if i + 2 <= n and price(i + 2) <= price(i + 1):
            i += 2
        else:
            i += 1
        path.append(i)
    return total, path


def min_cost_stop_short(cost):
    """The watch-out bug: the loop stops at the last stair, not at the top."""
    prev, cur = 0, 0
    for i in range(2, len(cost)):
        prev, cur = cur, min(cur + cost[i - 1], prev + cost[i - 2])
    return cur

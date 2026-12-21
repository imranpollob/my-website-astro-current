"""House Robber (LeetCode 198): every rung of the short, each a real solution.

Houses stand in a row, house i holds nums[i] dollars, and robbing two neighbouring
houses sets off the alarm. Find the most money that can be taken. best(n) is the most
from the first n houses: the last house is skipped (best(n - 1)) or robbed
(nums[n - 1] + best(n - 2), because the house next door is off limits).
"""


def rob_plain(nums):
    def best(n):
        if n == 0:
            return 0
        if n == 1:
            return nums[0]
        return max(best(n - 1), best(n - 2) + nums[n - 1])

    return best(len(nums))


def rob_memo(nums):
    memo = {}

    def best(n):
        if n == 0:
            return 0
        if n == 1:
            return nums[0]
        if n not in memo:
            memo[n] = max(best(n - 1), best(n - 2) + nums[n - 1])
        return memo[n]

    return best(len(nums))


def rob_table(nums):
    best = [0] * (len(nums) + 1)
    best[1] = nums[0]
    for n in range(2, len(nums) + 1):
        best[n] = max(best[n - 1], best[n - 2] + nums[n - 1])
    return best[-1]


def rob(nums):
    prev, cur = 0, 0
    for money in nums:
        new = max(cur, prev + money)
        prev, cur = cur, new
    return cur


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table_trace(nums):
    """best[0..n] as rob_table fills it, and for each n >= 1 a tuple
    (skip, rob, winner): skip = best[n-1], rob = best[n-2] + nums[n-1] (just nums[0] for n = 1),
    winner is 'rob' when rob beats skip and 'skip' otherwise (a tie counts as skip)."""
    best = [0] * (len(nums) + 1)
    steps = {}
    for n in range(1, len(nums) + 1):
        skip = best[n - 1]
        rob_ = (best[n - 2] if n >= 2 else 0) + nums[n - 1]
        steps[n] = (skip, rob_, "rob" if rob_ > skip else "skip")
        best[n] = max(skip, rob_)
    return best, steps


def two_trace(nums):
    """(prev, cur) after each house of rob, starting with (0, 0)."""
    prev, cur = 0, 0
    pairs = [(prev, cur)]
    for money in nums:
        prev, cur = cur, max(cur, prev + money)
        pairs.append((prev, cur))
    return pairs


def plain_calls(n):
    """How many times rob_plain's best(n) calls best(k), for each k from 0 to n."""
    count = [0] * (n + 1)

    def go(k):
        count[k] += 1
        if k <= 1:
            return
        go(k - 1)
        go(k - 2)

    go(n)
    return count


def plain_calls_total(n):
    """Total calls of best(n) without running it: calls(k) = 1 + calls(k-1) + calls(k-2)."""
    calls = [1, 1]
    for k in range(2, n + 1):
        calls.append(1 + calls[k - 1] + calls[k - 2])
    return calls[n]


def safe_plans(n):
    """How many sets of houses (including none) have no two neighbours: Fibonacci, f(n) = f(n-1) + f(n-2)."""
    a, b = 1, 2  # n = 0: the empty set; n = 1: none or the house
    if n == 0:
        return a
    for _ in range(n - 1):
        a, b = b, a + b
    return b


def best_plan(nums):
    """The set of house indexes (0-based) the table rung robs, walking back from the end."""
    best = [0] * (len(nums) + 1)
    best[1] = nums[0]
    for n in range(2, len(nums) + 1):
        best[n] = max(best[n - 1], best[n - 2] + nums[n - 1])
    picked, n = [], len(nums)
    while n >= 1:
        if n >= 2 and best[n] == best[n - 1]:
            n -= 1
        else:
            picked.append(n - 1)
            n -= 2
    return sorted(picked)


def greedy_biggest(nums):
    """The trap: take the biggest house, then the biggest one still allowed, and so on.
    Returns (total, picked indexes). Ties go to the earlier house."""
    taken = set()
    for i in sorted(range(len(nums)), key=lambda i: (-nums[i], i)):
        if i - 1 in taken or i + 1 in taken:
            continue
        taken.add(i)
    return sum(nums[i] for i in taken), sorted(taken)


def every_other(nums):
    """The other trap: rob every other house. Returns the better of odd or even places."""
    return max(sum(nums[0::2]), sum(nums[1::2]))


def rob_wrong(nums):
    """The watch-out bug: add the money to the latest best, not to the one before it."""
    prev, cur = 0, 0
    for money in nums:
        prev, cur = cur, max(cur, cur + money)
    return cur

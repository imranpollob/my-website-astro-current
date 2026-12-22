"""Target Sum (LeetCode 494): every rung of the short, each a real solution.

Put a plus or a minus in front of every number. Return how many ways of choosing
the signs make the numbers add up to `target`.
"""
from collections import Counter


def target_sum_plain(nums, target):
    def count(i, total):
        if i == len(nums):
            return 1 if total == target else 0
        plus = count(i + 1, total + nums[i])
        minus = count(i + 1, total - nums[i])
        return plus + minus

    return count(0, 0)


def target_sum_totals(nums, target):
    ways = Counter({0: 1})
    for x in nums:
        step = Counter()
        for total, n in ways.items():
            step[total + x] += n
            step[total - x] += n
        ways = step
    return ways[target]


def target_sum(nums, target):
    total = sum(nums)
    if abs(target) > total:
        return 0
    if (total + target) % 2:
        return 0
    goal = (total + target) // 2
    ways = [1] + [0] * goal
    for x in nums:
        for s in range(goal, x - 1, -1):
            ways[s] += ways[s - x]
    return ways[goal]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def skips_zeros(nums, target):
    """The bug on the watch-out card: a zero is treated as if it changes nothing."""
    return target_sum([x for x in nums if x != 0], target)


def winners(nums, target):
    """Every choice of signs that reaches the target, plus before minus."""
    found = []

    def go(i, total, signs):
        if i == len(nums):
            if total == target:
                found.append(signs)
            return
        go(i + 1, total + nums[i], signs + (1,))
        go(i + 1, total - nums[i], signs + (-1,))

    go(0, 0, ())
    return found


def tree_calls(nums):
    """Every call the plain recursion makes, in order: (i, total, signs so far)."""
    calls = []

    def go(i, total, signs):
        calls.append((i, total, signs))
        if i < len(nums):
            go(i + 1, total + nums[i], signs + (1,))
            go(i + 1, total - nums[i], signs + (-1,))

    go(0, 0, ())
    return calls


def totals_trace(nums):
    """The count of ways per running total, before any number and after each one."""
    ways = {0: 1}
    levels = [dict(ways)]
    for x in nums:
        step = Counter()
        for total, n in ways.items():
            step[total + x] += n
            step[total - x] += n
        ways = dict(step)
        levels.append(ways)
    return levels


def row_trace(nums, target):
    """For each number: (x, [(s, old, added, new), ...] right to left, row after)."""
    goal = (sum(nums) + target) // 2
    ways = [1] + [0] * goal
    steps = []
    for x in nums:
        updates = []
        for s in range(goal, x - 1, -1):
            old, add = ways[s], ways[s - x]
            ways[s] += ways[s - x]
            updates.append((s, old, add, ways[s]))
        steps.append((x, updates, list(ways)))
    return steps

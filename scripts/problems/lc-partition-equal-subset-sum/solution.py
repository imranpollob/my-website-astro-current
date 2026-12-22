"""Partition Equal Subset Sum (LeetCode 416): every rung of the short, each a real solution.

Return True when the numbers can be split into two groups with equal sums.
Every number goes into exactly one group, so the task is to find some numbers
that add to half of the total.
"""
from functools import cache


def can_partition_greedy(nums):
    """The shortcut on the "biggest first" card: each next biggest number joins the
    smaller group. Wrong in general."""
    groups = [0, 0]
    for x in sorted(nums, reverse=True):
        groups[groups.index(min(groups))] += x
    return groups[0] == groups[1]


def can_partition_plain(nums):
    total = sum(nums)
    if total % 2:
        return False

    def can(i, need):
        if need == 0:
            return True
        if i == len(nums) or need < 0:
            return False
        return can(i + 1, need - nums[i]) or can(i + 1, need)

    return can(0, total // 2)


def can_partition_memo(nums):
    total = sum(nums)
    if total % 2:
        return False

    @cache
    def can(i, need):
        if need == 0:
            return True
        if i == len(nums) or need < 0:
            return False
        return can(i + 1, need - nums[i]) or can(i + 1, need)

    return can(0, total // 2)


def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    reach = [True] + [False] * half
    for x in nums:
        for s in range(half, x - 1, -1):
            if reach[s - x]:
                reach[s] = True
        if reach[half]:
            return True
    return False


def can_partition_bits(nums):
    total = sum(nums)
    if total % 2:
        return False
    half = total // 2
    bits = 1
    for x in nums:
        bits |= bits << x
    return (bits >> half) & 1 == 1


# ---------- helpers for the figures and tests (not shown on cards) ----------

def search_trace(nums):
    """Every call the plain recursion makes, in order: (i, need, picked numbers)."""
    calls = []

    def can(i, need, picked):
        calls.append((i, need, picked))
        if need == 0:
            return True
        if i == len(nums) or need < 0:
            return False
        return can(i + 1, need - nums[i], picked + (nums[i],)) or can(i + 1, need, picked)

    total = sum(nums)
    if total % 2 == 0:
        can(0, total // 2, ())
    return calls


def memo_trace(nums):
    """Every call the memoised version makes, in order: (i, need, answered from memory)."""
    saved, calls = {}, []

    def can(i, need):
        calls.append((i, need, (i, need) in saved))
        if (i, need) not in saved:
            if need == 0:
                saved[i, need] = True
            elif i == len(nums) or need < 0:
                saved[i, need] = False
            else:
                saved[i, need] = can(i + 1, need - nums[i]) or can(i + 1, need)
        return saved[i, need]

    total = sum(nums)
    if total % 2 == 0:
        can(0, total // 2)
    return calls


def row_trace(nums):
    """For each number processed: (x, sums newly marked, row afterwards)."""
    half = sum(nums) // 2
    reach = [True] + [False] * half
    steps = []
    for x in nums:
        new = []
        for s in range(half, x - 1, -1):
            if reach[s - x] and not reach[s]:
                reach[s] = True
                new.append(s)
        steps.append((x, sorted(new), [s for s in range(half + 1) if reach[s]]))
        if reach[half]:
            break
    return steps


def low_to_high(nums):
    """The bug on the watch-out card: walking the row upward reuses a number."""
    half = sum(nums) // 2
    reach = [True] + [False] * half
    for x in nums:
        for s in range(x, half + 1):
            if reach[s - x]:
                reach[s] = True
    return sum(nums) % 2 == 0 and reach[half]


def plain_calls_all_twos(n):
    """Calls the plain recursion makes on n twos (n odd, so there is no split)."""
    @cache
    def count(left, need):
        if need == 0 or left == 0 or need < 0:
            return 1
        return 1 + count(left - 1, need - 2) + count(left - 1, need)

    return count(n, n)


def row_checks(nums):
    """Cells the one-row version looks at when no early stop happens."""
    half = sum(nums) // 2
    return sum(max(0, half - x + 1) for x in nums)

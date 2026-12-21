"""Longest Increasing Subsequence (LeetCode 300): every rung of the short, each a real solution.

Return the length of the longest strictly increasing subsequence of nums.
"""
from bisect import bisect_left
from bisect import bisect_right


def lis_subsets(nums):
    """Try every subset (keep or skip each number) and keep the longest increasing one."""
    n = len(nums)
    best = 0
    for mask in range(1 << n):
        picked = [nums[i] for i in range(n) if mask >> i & 1]
        if all(a < b for a, b in zip(picked, picked[1:])):
            best = max(best, len(picked))
    return best


def lis_plain(nums):
    def ends_at(i):
        best = 1
        for j in range(i):
            if nums[j] < nums[i]:
                best = max(best, ends_at(j) + 1)
        return best

    return max(ends_at(i) for i in range(len(nums)))


def lis_memo(nums):
    memo = {}

    def ends_at(i):
        if i not in memo:
            best = 1
            for j in range(i):
                if nums[j] < nums[i]:
                    best = max(best, ends_at(j) + 1)
            memo[i] = best
        return memo[i]

    return max(ends_at(i) for i in range(len(nums)))


def lis_table(nums):
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)


def lis_tails(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


def lis_tails_wrong(nums):
    """The bug on the watch-out card: bisect_right lets an equal number extend the row."""
    tails = []
    for x in nums:
        i = bisect_right(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table_trace(nums):
    """For each i: (i, reads, winner, value). reads = [(j, nums[j], dp[j])] for every earlier
    smaller number; winner is the first j with the largest dp[j] (as max() keeps it), or None."""
    dp = [1] * len(nums)
    steps = []
    for i in range(len(nums)):
        reads, winner = [], None
        for j in range(i):
            if nums[j] < nums[i]:
                reads.append((j, nums[j], dp[j]))
                if dp[j] + 1 > dp[i]:
                    dp[i], winner = dp[j] + 1, j
        steps.append((i, reads, winner, dp[i]))
    return dp, steps


def plain_calls(nums):
    """How many times the plain recursion calls ends_at(i), for each i, answering max over all i."""
    count = [0] * len(nums)

    def ends_at(i):
        count[i] += 1
        best = 1
        for j in range(i):
            if nums[j] < nums[i]:
                best = max(best, ends_at(j) + 1)
        return best

    max(ends_at(i) for i in range(len(nums)))
    return count


def tails_trace(nums):
    """For each number: (x, tails before, index, 'append' or 'replace', tails after)."""
    tails, steps = [], []
    for x in nums:
        before = list(tails)
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
            act = "append"
        else:
            tails[i] = x
            act = "replace"
        steps.append((x, before, i, act, list(tails)))
    return steps


def bisect_probes(tails, x):
    """The middle indexes bisect_left looks at, in order, and the answer (the figure replays them)."""
    lo, hi = 0, len(tails)
    probes = []
    while lo < hi:
        mid = (lo + hi) // 2
        probes.append(mid)
        if tails[mid] < x:
            lo = mid + 1
        else:
            hi = mid
    return probes, lo

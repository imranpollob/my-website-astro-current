"""LeetCode 287, Find the Duplicate Number: every rung, plus traces for the figures.

The array holds n + 1 numbers, each from 1 to n, and exactly one number repeats (two or more times).
Rules: do not change the array, and use constant extra space. No rung here breaks either one.
"""


def find_duplicate_pairs(nums):
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] == nums[j]:
                return nums[i]


def find_duplicate_count(nums):
    low, high = 1, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        count = sum(1 for x in nums if x <= mid)
        if count > mid:
            high = mid
        else:
            low = mid + 1
    return low


def find_duplicate(nums):
    slow = fast = 0
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break
    slow = 0
    while slow != fast:
        slow = nums[slow]
        fast = nums[fast]
    return slow


def trace_pairs(nums):
    """Every comparison the pair rung makes, as (i, j), ending on the match."""
    seen = []
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            seen.append((i, j))
            if nums[i] == nums[j]:
                return seen


def trace_count(nums):
    """Each halving round as (low, high, mid, count)."""
    rounds = []
    low, high = 1, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        count = sum(1 for x in nums if x <= mid)
        rounds.append((low, high, mid, count))
        if count > mid:
            high = mid
        else:
            low = mid + 1
    return rounds


def trace_walks(nums):
    """The two walks of find_duplicate: lists of (slow, fast) positions after each step."""
    first, second = [], []
    slow = fast = 0
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        first.append((slow, fast))
        if slow == fast:
            break
    slow = 0
    while slow != fast:
        slow = nums[slow]
        fast = nums[fast]
        second.append((slow, fast))
    return first, second


def path_from_zero(nums):
    """(tail, loop): positions before the loop, then the positions in it, walking from position 0."""
    order, at = [], 0
    while at not in order:
        order.append(at)
        at = nums[at]
    k = order.index(at)
    return order[:k], order[k:]

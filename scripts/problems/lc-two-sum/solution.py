"""Two Sum (LeetCode 1): every rung as its own function."""


def two_sum_pairs(nums, target):
    """The obvious way: try every pair of positions."""
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return [i, j]


def two_sum(nums, target):
    seen = {}
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            return [seen[need], i]
        seen[x] = i


def trace_pairs(nums, target):
    """Every pair the obvious way looks at, in order, with its sum, until it finds the answer."""
    events = []
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            events.append((i, j, nums[i] + nums[j]))
            if nums[i] + nums[j] == target:
                return events, [i, j]
    return events, None


def trace_map(nums, target):
    """One event per number: (position, number, partner needed, position found or None, map after the step)."""
    seen, events = {}, []
    for i, x in enumerate(nums):
        need = target - x
        if need in seen:
            events.append((i, x, need, seen[need], dict(seen)))
            return events, [seen[need], i]
        events.append((i, x, need, None, dict(seen)))
        seen[x] = i
        events[-1] = (i, x, need, None, dict(seen))
    return events, None


def two_sum_store_first(nums, target):
    """The bug: store the number before looking up its partner."""
    seen = {}
    for i, x in enumerate(nums):
        seen[x] = i
        need = target - x
        if need in seen:
            return [seen[need], i]

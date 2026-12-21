"""Missing Number (LeetCode 268): every rung as its own function."""


def missing_number_scan(nums):
    """The obvious way: try 0, 1, 2, ... and scan the whole list for each one."""
    for k in range(len(nums) + 1):
        found = False
        for x in nums:
            if x == k:
                found = True
                break
        if not found:
            return k


def missing_number_set(nums):
    """Write the list into a set first, so each look takes one step."""
    seen = set(nums)
    for k in range(len(nums) + 1):
        if k not in seen:
            return k


def missing_number_sum(nums):
    """Total of 0..n minus the total of the list."""
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)


def missing_number(nums):
    result = len(nums)
    for i, x in enumerate(nums):
        result ^= i ^ x
    return result


def missing_number_bug(nums):
    """The bug: start at zero, so n itself is never combined in."""
    result = 0
    for i, x in enumerate(nums):
        result ^= i ^ x
    return result


def trace_scan(nums):
    """One event per candidate: (candidate, looks, position found or None). Stops at the missing one."""
    events = []
    for k in range(len(nums) + 1):
        looks, pos = 0, None
        for i, x in enumerate(nums):
            looks += 1
            if x == k:
                pos = i
                break
        events.append((k, looks, pos))
        if pos is None:
            return events, k
    return events, None


def trace_xor(nums):
    """One event per position: (i, x, result before, result after)."""
    result = len(nums)
    events = []
    for i, x in enumerate(nums):
        before = result
        result ^= i ^ x
        events.append((i, x, before, result))
    return events, result

"""Contains Duplicate (LeetCode 217): every rung as its own function."""


def contains_duplicate_pairs(nums):
    """The obvious way: compare every pair of positions."""
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] == nums[j]:
                return True
    return False


def contains_duplicate_sorted(nums):
    """Middle rung: put the numbers in order, then equal numbers stand side by side."""
    nums = sorted(nums)
    for i in range(1, len(nums)):
        if nums[i] == nums[i - 1]:
            return True
    return False


def contains_duplicate(nums):
    seen = set()
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False


def contains_duplicate_oneliner(nums):
    """The short way: the set is always built in full."""
    return len(set(nums)) != len(nums)


def contains_duplicate_pairs_from_i(nums):
    """The bug: the inner loop starts at i, so a number is compared with itself."""
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if nums[i] == nums[j]:
                return True
    return False


def contains_duplicate_add_first(nums):
    """The bug: the number is added before it is looked up, so it always finds itself."""
    seen = set()
    for x in nums:
        seen.add(x)
        if x in seen:
            return True
    return False


def trace_pairs(nums):
    """Every pair the obvious way compares, in order: (i, j, equal), until it finds a repeat."""
    events = []
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            events.append((i, j, nums[i] == nums[j]))
            if nums[i] == nums[j]:
                return events, True
    return events, False


def trace_sorted(nums):
    """The sorted list, then every neighbour pair compared: (k, equal), until a repeat."""
    s = sorted(nums)
    events = []
    for k in range(1, len(s)):
        events.append((k - 1, s[k] == s[k - 1]))
        if s[k] == s[k - 1]:
            return s, events, True
    return s, events, False


def trace_set(nums):
    """One event per number read: (position, number, already in the set?, the set after the step)."""
    seen, events = set(), []
    for i, x in enumerate(nums):
        if x in seen:
            events.append((i, x, True, sorted(seen)))
            return events, True
        seen.add(x)
        events.append((i, x, False, sorted(seen)))
    return events, False

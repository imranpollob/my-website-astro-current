"""Longest Consecutive Sequence (LeetCode 128): every rung as its own function."""


def longest_naive(nums):
    """The obvious way: count up from every number, searching the list for each next value."""
    best = 0
    for x in nums:
        n = 1
        while x + n in nums:  # a scan of the whole list
            n += 1
        best = max(best, n)
    return best


def longest_sorted(nums):
    """Middle rung: sort, then walk once, growing a run while each number is one more."""
    if not nums:
        return 0
    nums = sorted(nums)
    best = run = 1
    for i in range(1, len(nums)):
        if nums[i] == nums[i - 1]:
            continue
        if nums[i] == nums[i - 1] + 1:
            run += 1
        else:
            run = 1
        best = max(best, run)
    return best


def longest_consecutive(nums):
    seen = set(nums)
    best = 0
    for x in seen:
        if x - 1 not in seen:
            end = x + 1
            while end in seen:
                end += 1
            best = max(best, end - x)
    return best


def longest_sorted_bug(nums):
    """The bug: a repeated number is treated like a gap, so it breaks the run."""
    if not nums:
        return 0
    nums = sorted(nums)
    best = run = 1
    for i in range(1, len(nums)):
        if nums[i] == nums[i - 1] + 1:
            run += 1
        else:
            run = 1
        best = max(best, run)
    return best


def trace_naive(nums):
    """One event per start, in list order: (start, [(value looked for, found)], count)."""
    events = []
    for x in nums:
        n, looks = 1, []
        while True:
            found = x + n in nums
            looks.append((x + n, found))
            if not found:
                break
            n += 1
        events.append((x, looks, n))
    return events


def trace_sorted(nums):
    """One event per number of the sorted list: (number, run length after it, best so far)."""
    nums = sorted(nums)
    events, best, run = [(nums[0], 1, 1)], 1, 1
    for i in range(1, len(nums)):
        if nums[i] == nums[i - 1]:
            continue
        if nums[i] == nums[i - 1] + 1:
            run += 1
        else:
            run = 1
        best = max(best, run)
        events.append((nums[i], run, best))
    return events


def trace_set(nums):
    """One event per number, in list order: (x, is a front, chain of values counted, best so far)."""
    seen, best, events = set(nums), 0, []
    for x in nums:
        if x - 1 in seen:
            events.append((x, False, [], best))
            continue
        end = x + 1
        while end in seen:
            end += 1
        best = max(best, end - x)
        events.append((x, True, list(range(x, end)), best))
    return events


def count_set_lookups(nums):
    """Set lookups the final rung makes, building the set aside: front tests plus counting checks."""
    seen, n = set(nums), 0
    for x in seen:
        n += 1
        if x - 1 not in seen:
            end = x + 1
            n += 1
            while end in seen:
                end += 1
                n += 1
    return n


def count_set_lookups_over_list(nums):
    """The same loop over the list instead of the set: a repeated front is counted again each time."""
    seen, n = set(nums), 0
    for x in nums:
        n += 1
        if x - 1 not in seen:
            end = x + 1
            n += 1
            while end in seen:
                end += 1
                n += 1
    return n

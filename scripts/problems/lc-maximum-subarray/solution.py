"""Maximum Subarray (LeetCode 53): every rung as its own function."""


def max_subarray_cubic(nums):
    """The plain way: add up every stretch from scratch."""
    best = nums[0]
    for start in range(len(nums)):
        for end in range(start, len(nums)):
            total = 0
            for k in range(start, end + 1):
                total += nums[k]
            best = max(best, total)
    return best


def max_subarray_running(nums):
    """Better: keep a running total for each start."""
    best = nums[0]
    for start in range(len(nums)):
        total = 0
        for end in range(start, len(nums)):
            total += nums[end]
            best = max(best, total)
    return best


def max_subarray(nums):
    best = nums[0]
    total = 0
    for x in nums:
        if total < 0:
            total = 0
        total += x
        best = max(best, total)
    return best


def trace_stretches(nums):
    """Every stretch the plain way adds up, in order: (start, end, total). Indexes count from zero."""
    out = []
    for start in range(len(nums)):
        total = 0
        for end in range(start, len(nums)):
            total += nums[end]
            out.append((start, end, total))
    return out


def trace_greedy(nums):
    """One event per number: (index, total before, dropped, total after, best after, start of the stretch)."""
    best, total, start, events = nums[0], 0, 0, []
    for i, x in enumerate(nums):
        before = total
        dropped = total < 0
        if dropped:
            total = 0
            start = i
        total += x
        best = max(best, total)
        events.append((i, before, dropped, total, best, start))
    return events


def max_subarray_zero_bug(nums):
    """The bug: start best at zero. It never allows a negative answer."""
    best = 0
    total = 0
    for x in nums:
        if total < 0:
            total = 0
        total += x
        best = max(best, total)
    return best


def max_subarray_skip_bug(nums):
    """The bug: add every positive number. It skips the negatives in between, so it is not a stretch."""
    return sum(x for x in nums if x > 0) or max(nums)

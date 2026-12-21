"""Maximum Product Subarray (LeetCode 152): every rung as its own function."""


def max_product_cubic(nums):
    """The plain way: multiply every stretch from scratch."""
    best = nums[0]
    for start in range(len(nums)):
        for end in range(start, len(nums)):
            total = 1
            for k in range(start, end + 1):
                total *= nums[k]
            best = max(best, total)
    return best


def max_product_running(nums):
    """Better: keep a running product for each start."""
    best = nums[0]
    for start in range(len(nums)):
        total = 1
        for end in range(start, len(nums)):
            total *= nums[end]
            best = max(best, total)
    return best


def max_product(nums):
    best = hi = lo = nums[0]
    for x in nums[1:]:
        a = hi * x
        b = lo * x
        hi = max(x, a, b)
        lo = min(x, a, b)
        best = max(best, hi)
    return best


def trace_stretches(nums):
    """Every stretch the plain way multiplies, in order: (start, end, product). Indexes count from zero."""
    out = []
    for start in range(len(nums)):
        total = 1
        for end in range(start, len(nums)):
            total *= nums[end]
            out.append((start, end, total))
    return out


def trace_hi_lo(nums):
    """One event per number: (index, x, a, b, hi after, lo after, best after).
    Index zero starts all three at the first number, with no a and b (None)."""
    best = hi = lo = nums[0]
    events = [(0, nums[0], None, None, hi, lo, best)]
    for i in range(1, len(nums)):
        x = nums[i]
        a = hi * x
        b = lo * x
        hi = max(x, a, b)
        lo = min(x, a, b)
        best = max(best, hi)
        events.append((i, x, a, b, hi, lo, best))
    return events


def trace_biggest_only(nums):
    """The shortcut that fails: keep only the biggest product ending here. One event per number: (index, product ending here, best)."""
    cur = best = nums[0]
    events = [(0, cur, best)]
    for i in range(1, len(nums)):
        cur = max(nums[i], cur * nums[i])
        best = max(best, cur)
        events.append((i, cur, best))
    return events


def max_product_biggest_only(nums):
    """The shortcut that fails: copy the sum trick and keep only the biggest product ending here."""
    return trace_biggest_only(nums)[-1][2]


def max_product_order_bug(nums):
    """The bug: lo is computed from the new hi instead of the old one."""
    best = hi = lo = nums[0]
    for x in nums[1:]:
        hi = max(x, hi * x, lo * x)
        lo = min(x, hi * x, lo * x)
        best = max(best, hi)
    return best

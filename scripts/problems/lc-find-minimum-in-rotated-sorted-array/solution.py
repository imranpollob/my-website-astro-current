"""Find Minimum in Rotated Sorted Array (LeetCode 153): every rung as its own function."""


def find_min_scan(nums):
    """Rung 1, the obvious way: look at every number and keep the smallest."""
    best = nums[0]
    for x in nums:
        if x < best:
            best = x
    return best


def find_min_drop(nums):
    """Rung 2: walk until the order drops. The number after the drop is the smallest."""
    for i in range(len(nums) - 1):
        if nums[i] > nums[i + 1]:
            return nums[i + 1]
    return nums[0]


def find_min(nums):
    """Rung 3: look at the middle, compare it with the last number of the range."""
    low, high = 0, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        if nums[mid] > nums[high]:
            low = mid + 1
        else:
            high = mid
    return nums[low]


def find_min_bug(nums):
    """The classic slip: high moves before the middle, which can skip the answer."""
    low, high = 0, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        if nums[mid] > nums[high]:
            low = mid + 1
        else:
            high = mid - 1
    return nums[low]


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_scan(nums):
    """One event per look: (index, best so far after the look)."""
    best, events = nums[0], []
    for i, x in enumerate(nums):
        if x < best:
            best = x
        events.append((i, best))
    return events


def trace_drop(nums):
    """One event per pair compared: (i, nums[i] > nums[i + 1]). Stops at the drop."""
    events = []
    for i in range(len(nums) - 1):
        drop = nums[i] > nums[i + 1]
        events.append((i, drop))
        if drop:
            return events, i + 1
    return events, 0


def trace_binary(nums):
    """One event per loop turn: (low, mid, high, 'right' or 'left'), then the final index."""
    low, high, events = 0, len(nums) - 1, []
    while low < high:
        mid = (low + high) // 2
        if nums[mid] > nums[high]:
            events.append((low, mid, high, "right"))
            low = mid + 1
        else:
            events.append((low, mid, high, "left"))
            high = mid
    return events, low

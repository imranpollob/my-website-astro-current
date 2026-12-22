"""Binary Search (LeetCode 704): every rung as its own function."""
from math import isqrt


def search_scan(nums, target):
    """Rung 1, the obvious way: look at every spot from the left."""
    for i, x in enumerate(nums):
        if x == target:
            return i
    return -1


def search_jump(nums, target):
    """Rung 2: jump ahead one block at a time, then walk inside one block (jump search)."""
    n = len(nums)
    size = max(1, isqrt(n))
    start = 0
    while start < n and nums[min(start + size, n) - 1] < target:
        start += size
    for i in range(start, min(start + size, n)):
        if nums[i] == target:
            return i
    return -1


def search(nums, target):
    """Rung 3: look at the middle of the range and drop the side that cannot hold the target."""
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def search_stops_early(nums, target):
    """A common slip: the loop stops while one spot is still unchecked."""
    low, high = 0, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def search_stuck(nums, target, limit=100):
    """A common slip: low = mid keeps the middle, so the range can stop shrinking.

    Returns None when it is still looping after `limit` looks.
    """
    low, high = 0, len(nums) - 1
    for _ in range(limit):
        if low > high:
            return -1
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            low = mid
        else:
            high = mid - 1
    return None


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_scan(nums, target):
    """Spots looked at, in order, and the answer."""
    seen = []
    for i, x in enumerate(nums):
        seen.append(i)
        if x == target:
            return seen, i
    return seen, -1


def trace_jump(nums, target):
    """Block ends checked, then spots walked inside the block, and the answer."""
    n = len(nums)
    size = max(1, isqrt(n))
    start, jumps = 0, []
    while start < n:
        end = min(start + size, n) - 1
        jumps.append(end)
        if nums[end] >= target:
            break
        start += size
    steps = []
    for i in range(start, min(start + size, n)):
        steps.append(i)
        if nums[i] == target:
            return jumps, steps, i
    return jumps, steps, -1


def trace_search(nums, target):
    """Steps of search: (low, mid, high, move) with move 'hit', 'low' or 'high'.

    Then the answer and the final (low, high).
    """
    steps, low, high = [], 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            steps.append((low, mid, high, "hit"))
            return steps, mid, (low, high)
        if nums[mid] < target:
            steps.append((low, mid, high, "low"))
            low = mid + 1
        else:
            steps.append((low, mid, high, "high"))
            high = mid - 1
    return steps, -1, (low, high)

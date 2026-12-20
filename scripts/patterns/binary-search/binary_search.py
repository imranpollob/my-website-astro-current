def binary_search(nums, target):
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


def first_at_least(nums, target):
    low, high = 0, len(nums)
    while low < high:
        mid = (low + high) // 2
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid
    return low


def search_rotated(nums, target):
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[low] <= nums[mid]:
            if nums[low] <= target < nums[mid]:
                high = mid - 1
            else:
                low = mid + 1
        else:
            if nums[mid] < target <= nums[high]:
                low = mid + 1
            else:
                high = mid - 1
    return -1


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_search(nums, target):
    """Steps of binary_search: (low, mid, high) before each look."""
    steps, low, high = [], 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        steps.append((low, mid, high))
        if nums[mid] == target:
            break
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return steps


def trace_first(nums, target):
    """Steps of first_at_least: (low, mid, high) before each look, then the final (low, high)."""
    steps, low, high = [], 0, len(nums)
    while low < high:
        mid = (low + high) // 2
        steps.append((low, mid, high))
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid
    return steps, (low, high)


def trace_rotated(nums, target):
    """Steps of search_rotated: (low, mid, high, sorted_half) with sorted_half 'left' or 'right' (None on a hit)."""
    steps, low, high = [], 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            steps.append((low, mid, high, None))
            break
        if nums[low] <= nums[mid]:
            steps.append((low, mid, high, "left"))
            if nums[low] <= target < nums[mid]:
                high = mid - 1
            else:
                low = mid + 1
        else:
            steps.append((low, mid, high, "right"))
            if nums[mid] < target <= nums[high]:
                low = mid + 1
            else:
                high = mid - 1
    return steps

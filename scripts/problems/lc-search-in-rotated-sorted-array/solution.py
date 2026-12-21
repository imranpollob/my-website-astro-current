"""Search in Rotated Sorted Array (LeetCode 33): every rung as its own function."""


def search_scan(nums, target):
    """Rung 1, the obvious way: look at every number until one matches."""
    for i, x in enumerate(nums):
        if x == target:
            return i
    return -1


def search_plain(nums, target):
    """The tempting shortcut: ordinary halving that ignores the turn. It can miss the target."""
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


def find_turn(nums):
    """Index of the smallest number (where the order turns), by halving: part four."""
    low, high = 0, len(nums) - 1
    while low < high:
        mid = (low + high) // 2
        if nums[mid] > nums[high]:
            low = mid + 1
        else:
            high = mid
    return low


def search_sorted(nums, target, low, high):
    """Ordinary halving inside nums[low..high], which is in order."""
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def search_two_pass(nums, target):
    """Rung 2: find the turn, pick the piece that can hold the target, search that piece."""
    turn = find_turn(nums)
    if nums[turn] <= target <= nums[-1]:
        return search_sorted(nums, target, turn, len(nums) - 1)
    return search_sorted(nums, target, 0, turn - 1)


def search(nums, target):
    """Rung 3: one pass. One half of the range is always in order; keep it only if it can hold the target."""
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
        elif nums[mid] < target <= nums[high]:
            low = mid + 1
        else:
            high = mid - 1
    return -1


def search_bug(nums, target):
    """The classic slip: a strict test for the sorted half fails when low and mid are the same spot."""
    low, high = 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            return mid
        if nums[low] < nums[mid]:
            if nums[low] <= target < nums[mid]:
                high = mid - 1
            else:
                low = mid + 1
        elif nums[mid] < target <= nums[high]:
            low = mid + 1
        else:
            high = mid - 1
    return -1


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_scan(nums, target):
    """Indexes looked at, in order, and the answer."""
    seen = []
    for i, x in enumerate(nums):
        seen.append(i)
        if x == target:
            return seen, i
    return seen, -1


def trace_plain(nums, target):
    """Steps of search_plain: (low, mid, high), and the answer."""
    steps, low, high = [], 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        steps.append((low, mid, high))
        if nums[mid] == target:
            return steps, mid
        if nums[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return steps, -1


def trace_turn(nums):
    """Steps of find_turn: (low, mid, high, 'right' or 'left'), then the turn index."""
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


def trace_piece(nums, target, low, high):
    """Steps of search_sorted: (low, mid, high, move) with move 'hit', 'low' or 'high'; then the answer."""
    events = []
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            events.append((low, mid, high, "hit"))
            return events, mid
        if nums[mid] < target:
            events.append((low, mid, high, "low"))
            low = mid + 1
        else:
            events.append((low, mid, high, "high"))
            high = mid - 1
    return events, -1


def trace_one(nums, target):
    """Steps of search: (low, mid, high, half, keep).

    half is the sorted half, 'left' or 'right' (None on a hit); keep says whether the target
    lies in that half. Then the answer.
    """
    steps, low, high = [], 0, len(nums) - 1
    while low <= high:
        mid = (low + high) // 2
        if nums[mid] == target:
            steps.append((low, mid, high, None, None))
            return steps, mid
        if nums[low] <= nums[mid]:
            keep = nums[low] <= target < nums[mid]
            steps.append((low, mid, high, "left", keep))
            if keep:
                high = mid - 1
            else:
                low = mid + 1
        else:
            keep = nums[mid] < target <= nums[high]
            steps.append((low, mid, high, "right", keep))
            if keep:
                low = mid + 1
            else:
                high = mid - 1
    return steps, -1

"""Two Sum II, Input Array Is Sorted (LeetCode 167). Every rung is its own function.

The code cards show two_sum_brute and two_sum line for line.
All three return the two positions counted from one, smaller first.
"""


def two_sum_brute(numbers, target):
    n = len(numbers)
    for i in range(n):
        for j in range(i + 1, n):
            if numbers[i] + numbers[j] == target:
                return [i + 1, j + 1]
    return []


def two_sum_binary(numbers, target):
    for i in range(len(numbers)):
        need = target - numbers[i]
        low, high = i + 1, len(numbers) - 1
        while low <= high:
            mid = (low + high) // 2
            if numbers[mid] == need:
                return [i + 1, mid + 1]
            if numbers[mid] < need:
                low = mid + 1
            else:
                high = mid - 1
    return []


def two_sum(numbers, target):
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return [left + 1, right + 1]
        if total < target:
            left += 1
        else:
            right -= 1
    return []


# ---------- what the walks show ----------
def trace_brute(numbers, target):
    """(i, j, total) for every pair the first rung adds up, in order, ending at the match."""
    out = []
    for i in range(len(numbers)):
        for j in range(i + 1, len(numbers)):
            out.append((i, j, numbers[i] + numbers[j]))
            if out[-1][2] == target:
                return out
    return out


def trace_binary(numbers, target):
    """One entry per first number: (i, need, [(low, high, mid), ...], found mid or None)."""
    out = []
    for i in range(len(numbers)):
        need = target - numbers[i]
        low, high = i + 1, len(numbers) - 1
        looks, found = [], None
        while low <= high:
            mid = (low + high) // 2
            looks.append((low, high, mid))
            if numbers[mid] == need:
                found = mid
                break
            if numbers[mid] < need:
                low = mid + 1
            else:
                high = mid - 1
        out.append((i, need, looks, found))
        if found is not None:
            return out
    return out


def trace(numbers, target):
    """(left, right, total, move) for every sum of the walk. move is "left", "right" or "found"."""
    left, right = 0, len(numbers) - 1
    out = []
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            out.append((left, right, total, "found"))
            return out
        if total < target:
            out.append((left, right, total, "left"))
            left += 1
        else:
            out.append((left, right, total, "right"))
            right -= 1
    return out


def zero_based_bug(numbers, target):
    """The Watch out card: the walk is right, but the positions are counted from zero."""
    left, right = two_sum(numbers, target)
    return [left - 1, right - 1]

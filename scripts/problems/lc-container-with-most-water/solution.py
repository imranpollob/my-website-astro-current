"""Container With Most Water (LeetCode 11). Every rung is its own function.

The code cards show max_area_brute and max_area line for line.
"""


def max_area_brute(h):
    best = 0
    for i in range(len(h)):
        for j in range(i + 1, len(h)):
            level = min(h[i], h[j])
            best = max(best, level * (j - i))
    return best


def max_area(h):
    left, right = 0, len(h) - 1
    best = 0
    while left < right:
        level = min(h[left], h[right])
        area = level * (right - left)
        best = max(best, area)
        if h[left] < h[right]:
            left += 1
        else:
            right -= 1
    return best


def trace(h):
    """The steps the walk shows: (left, right, level, area, best after this step, side that moves)."""
    left, right = 0, len(h) - 1
    best, steps = 0, []
    while left < right:
        level = min(h[left], h[right])
        area = level * (right - left)
        best = max(best, area)
        side = "left" if h[left] < h[right] else "right"
        steps.append((left, right, level, area, best, side))
        if side == "left":
            left += 1
        else:
            right -= 1
    return steps


def area(h, i, j):
    return min(h[i], h[j]) * (j - i)

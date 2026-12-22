"""LeetCode 875, Koko Eating Bananas: the smallest speed that clears every pile within h hours.

Constraints: 1 <= len(piles) <= 10**4, len(piles) <= h <= 10**9, 1 <= piles[i] <= 10**9.
"""


def hours_needed(piles, k):
    total = 0
    for p in piles:
        total += (p + k - 1) // k
    return total


def min_speed_try_each(piles, h):
    """The obvious way: speed 1, 2, 3, ... until one is fast enough."""
    speed = 1
    while hours_needed(piles, speed) > h:
        speed += 1
    return speed


def min_speed(piles, h):
    low, high = 1, max(piles)
    while low < high:
        mid = (low + high) // 2
        if hours_needed(piles, mid) <= h:
            high = mid
        else:
            low = mid + 1
    return low


# ---------- the two slips shown on the "Watch out" cards (wrong on purpose) ----------

def min_speed_drops_mid(piles, h):
    """Wrong: throws away a middle speed that was fast enough."""
    low, high = 1, max(piles)
    while low < high:
        mid = (low + high) // 2
        if hours_needed(piles, mid) <= h:
            high = mid - 1
        else:
            low = mid + 1
    return low


def hours_rounded_down(piles, speed):
    """Wrong: a part hour is not counted."""
    return sum(p // speed for p in piles)


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_try_each(piles, h):
    """(speed, hours) for every speed the obvious way counts."""
    steps, speed = [], 1
    while True:
        steps.append((speed, hours_needed(piles, speed)))
        if steps[-1][1] <= h:
            return steps
        speed += 1


def trace_search(piles, h):
    """(low, mid, high, hours) before each move of min_speed, then the answer."""
    steps, low, high = [], 1, max(piles)
    while low < high:
        mid = (low + high) // 2
        total = hours_needed(piles, mid)
        steps.append((low, mid, high, total))
        if total <= h:
            high = mid
        else:
            low = mid + 1
    return steps, low

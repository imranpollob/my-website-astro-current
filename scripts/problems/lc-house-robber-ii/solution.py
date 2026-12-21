"""House Robber II (LeetCode 213): every rung of the short, each a real solution.

Houses stand in a circle, house i holds nums[i] dollars, and robbing two neighbouring
houses sets off the alarm. The first and last houses are neighbours. Find the most
money that can be taken. The first and last house are never both robbed, so every safe
plan lives on the street without the first house, or on the street without the last.
"""


def rob_brute(nums):
    n = len(nums)
    if n == 1:
        return nums[0]  # one house has no neighbour
    best = 0
    for mask in range(1 << n):
        safe = all(not (mask >> i & 1 and mask >> (i + 1) % n & 1) for i in range(n))
        if safe:
            best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
    return best


def line_table(nums):
    best = [0] * (len(nums) + 1)
    for n in range(1, len(nums) + 1):
        skip = best[n - 1]
        take = (best[n - 2] if n >= 2 else 0) + nums[n - 1]
        best[n] = max(skip, take)
    return best[-1]


def rob_tables(nums):
    if len(nums) == 1:
        return nums[0]
    return max(line_table(nums[1:]), line_table(nums[:-1]))


def rob_line(nums):
    prev, cur = 0, 0
    for x in nums:
        prev, cur = cur, max(cur, prev + x)
    return cur


def rob(nums):
    if len(nums) == 1:
        return nums[0]
    skip_first = rob_line(nums[1:])
    skip_last = rob_line(nums[:-1])
    return max(skip_first, skip_last)


# ---------- helpers for the figures and tests (not shown on cards) ----------

def safe_sets(n):
    """Every set of house indexes (as a sorted tuple) with no two neighbours on a circle of n houses,
    the empty set included, in bitmask order. n = 1 has no neighbour pairs."""
    sets = []
    for mask in range(1 << n):
        if n >= 2 and any(mask >> i & 1 and mask >> (i + 1) % n & 1 for i in range(n)):
            continue
        sets.append(tuple(i for i in range(n) if mask >> i & 1))
    return sets


def lucas(n):
    """How many safe sets (the empty set included) a circle of n >= 2 houses has: the Lucas numbers,
    L(n) = L(n-1) + L(n-2), with L(1) = 1 and L(2) = 3 (a pair of neighbours: none, or either one)."""
    a, b = 1, 3
    for _ in range(n - 1):
        a, b = b, a + b
    return a


def table_trace(nums):
    """best[0..n] for a street as line_table fills it, and for each n >= 1 a tuple
    (skip, take, winner): skip = best[n-1], take = best[n-2] + nums[n-1] (just nums[n-1] for n = 1),
    winner is 'take' when take beats skip and 'skip' otherwise (a tie counts as skip)."""
    best = [0] * (len(nums) + 1)
    steps = {}
    for n in range(1, len(nums) + 1):
        skip = best[n - 1]
        take = (best[n - 2] if n >= 2 else 0) + nums[n - 1]
        steps[n] = (skip, take, "take" if take > skip else "skip")
        best[n] = max(skip, take)
    return best, steps


def two_trace(nums):
    """(prev, cur) after each house of rob_line, starting with (0, 0)."""
    prev, cur = 0, 0
    pairs = [(prev, cur)]
    for x in nums:
        prev, cur = cur, max(cur, prev + x)
        pairs.append((prev, cur))
    return pairs


def street_plan(nums):
    """The set of house indexes (0-based, within the street) that line_table robs, walking back from the end."""
    best, _ = table_trace(nums)
    picked, n = [], len(nums)
    while n >= 1:
        if n >= 2 and best[n] == best[n - 1]:
            n -= 1
        else:
            picked.append(n - 1)
            n -= 2
    return sorted(picked)


def rob_as_a_line(nums):
    """The trap: forget the circle and solve the houses as one straight street."""
    return rob_line(nums)


def rob_one_house_bug(nums):
    """The watch-out bug: always cut, even for one house, where both streets are empty."""
    return max(rob_line(nums[1:]), rob_line(nums[:-1]))

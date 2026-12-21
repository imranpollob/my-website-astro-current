"""3Sum (LeetCode 15). Every rung is its own function.

The code cards show lines of three_sum_brute, three_sum and pairs, line for line.
"""


def three_sum_brute(a):
    """Rung 1: every triple of positions. Keep each different triple once, using a set."""
    found = set()
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if a[i] + a[j] + a[k] == 0:
                    t = sorted((a[i], a[j], a[k]))
                    found.add(tuple(t))
    return [list(t) for t in sorted(found)]


def three_sum_hash(nums):
    """A middle rung, used only as a cross-check: sort, then a set of seen numbers per first number."""
    nums = sorted(nums)
    found = set()
    for i in range(len(nums) - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue
        seen = set()
        for j in range(i + 1, len(nums)):
            need = -nums[i] - nums[j]
            if need in seen:
                found.add((nums[i], need, nums[j]))
            seen.add(nums[j])
    return [list(t) for t in sorted(found)]


def three_sum(nums):
    """Rung 2: sort, fix the first number, then two pointers on the numbers to its right."""
    a = sorted(nums)
    result = []
    for i in range(len(a) - 2):
        if i > 0 and a[i] == a[i - 1]:
            continue
        for lo, hi in pairs(a, i + 1, -a[i]):
            result.append([a[i], a[lo], a[hi]])
    return result


def pairs(a, start, target):
    lo, hi = start, len(a) - 1
    while lo < hi:
        s = a[lo] + a[hi]
        if s < target:
            lo += 1
        elif s > target:
            hi -= 1
        else:
            yield lo, hi
            lo += 1
            hi -= 1
            while lo < hi and a[lo] == a[lo - 1]:
                lo += 1


def trace(nums):
    """The events the walk shows, on the sorted list. Each is a tuple:
    ("eval", i, left, right, total, move)  move is "left", "right" or "match"
    ("skip_dup", i)                        first number equals the one before it
    ("skip_left", i, left)                 after a match, left passes a repeat
    """
    nums = sorted(nums)
    events = []
    for i in range(len(nums) - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            events.append(("skip_dup", i))
            continue
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = nums[i] + nums[left] + nums[right]
            if total < 0:
                events.append(("eval", i, left, right, total, "left"))
                left += 1
            elif total > 0:
                events.append(("eval", i, left, right, total, "right"))
                right -= 1
            else:
                events.append(("eval", i, left, right, total, "match"))
                left += 1
                right -= 1
                while left < right and nums[left] == nums[left - 1]:
                    events.append(("skip_left", i, left))
                    left += 1
    return events


def three_sum_no_skip(nums):
    """The bug on the Watch out card: no repeat skipping at all."""
    nums = sorted(nums)
    result = []
    for i in range(len(nums) - 2):
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = nums[i] + nums[left] + nums[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                result.append([nums[i], nums[left], nums[right]])
                left += 1
                right -= 1
    return result


def three_sum_skip_next(nums):
    """The second bug: skip a first number when it equals the NEXT one. Loses triples such as [0, 0, 0]."""
    nums = sorted(nums)
    result = []
    for i in range(len(nums) - 2):
        if i + 1 < len(nums) and nums[i] == nums[i + 1]:
            continue
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = nums[i] + nums[left] + nums[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                result.append([nums[i], nums[left], nums[right]])
                left += 1
                right -= 1
                while left < right and nums[left] == nums[left - 1]:
                    left += 1
    return result

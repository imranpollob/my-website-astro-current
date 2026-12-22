"""Combination Sum II (LeetCode 40): every rung of the short, each a real solution.

Return every different group of the given numbers that adds up to the target.
Each place in the list may be used once. Two groups are the same when they hold
the same values the same number of times.
"""


def combination_sum2_every_choice(candidates, target):
    """The obvious way: take or leave every number, then drop repeated groups."""
    found, path = set(), []

    def decide(i):
        if i == len(candidates):
            if sum(path) == target:
                found.add(tuple(sorted(path)))
            return
        path.append(candidates[i])
        decide(i + 1)
        path.pop()
        decide(i + 1)

    decide(0)
    return [list(group) for group in sorted(found)]


def combination_sum2_forward(candidates, target):
    """Only pick from later places, stop when too big, still drop repeats at the end."""
    nums = sorted(candidates)
    found, path = set(), []

    def pick(start, rest):
        if rest == 0:
            found.add(tuple(path))
            return
        for i in range(start, len(nums)):
            if nums[i] > rest:
                break
            path.append(nums[i])
            pick(i + 1, rest - nums[i])
            path.pop()

    pick(0, target)
    return [list(group) for group in sorted(found)]


def combination_sum2(candidates, target):
    nums = sorted(candidates)
    answers, path = [], []

    def pick(start, rest):
        if rest == 0:
            answers.append(path[:])
            return
        for i in range(start, len(nums)):
            if nums[i] > rest:
                break
            if i > start and nums[i] == nums[i - 1]:
                continue
            path.append(nums[i])
            pick(i + 1, rest - nums[i])
            path.pop()

    pick(0, target)
    return answers


# ---------- helpers for the figures and tests (not shown on cards) ----------

def combination_sum2_skip_past_zero(candidates, target):
    """The bug on the watch-out card: i > 0 instead of i > start."""
    nums = sorted(candidates)
    answers, path = [], []

    def pick(start, rest):
        if rest == 0:
            answers.append(path[:])
            return
        for i in range(start, len(nums)):
            if nums[i] > rest:
                break
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            path.append(nums[i])
            pick(i + 1, rest - nums[i])
            path.pop()

    pick(0, target)
    return answers


def trace(candidates, target):
    """The events of combination_sum2, for the walk figures.
    Each event is (kind, path, rest), where path is a tuple of places in the sorted list:
    place (a number is picked, rest is what is left), found, dead (nothing more can be
    picked and rest > 0), skip (an equal number at the same step; path ends with the
    skipped place), undo."""
    nums = sorted(candidates)
    events, path = [], []

    def pick(start, rest):
        if rest == 0:
            events.append(("found", tuple(path), 0))
            return
        fitted = False
        for i in range(start, len(nums)):
            if nums[i] > rest:
                break
            if i > start and nums[i] == nums[i - 1]:
                events.append(("skip", tuple(path) + (i,), rest - nums[i]))
                continue
            fitted = True
            path.append(i)
            events.append(("place", tuple(path), rest - nums[i]))
            pick(i + 1, rest - nums[i])
            events.append(("undo", tuple(path), rest - nums[i]))
            path.pop()
        if not fitted:
            events.append(("dead", tuple(path), rest))

    pick(0, target)
    return events


def calls(candidates, target, rung):
    """How many times the recursive function of a rung runs: 'choice', 'forward' or 'skip'."""
    nums = sorted(candidates)
    count = 0

    def decide(i):
        nonlocal count
        count += 1
        if i < len(nums):
            decide(i + 1)
            decide(i + 1)

    def pick(start, rest):
        nonlocal count
        count += 1
        if rest == 0:
            return
        for i in range(start, len(nums)):
            if nums[i] > rest:
                break
            if rung == "skip" and i > start and nums[i] == nums[i - 1]:
                continue
            pick(i + 1, rest - nums[i])

    if rung == "choice":
        decide(0)
    else:
        pick(0, target)
    return count


def groups_up_to(total):
    """How many different groups of positive whole numbers add up to at most total
    (the empty group counts): the sum of the partition numbers p(0) to p(total)."""
    ways = [1] + [0] * total
    for value in range(1, total + 1):
        for amount in range(value, total + 1):
            ways[amount] += ways[amount - value]
    return sum(ways)

"""LeetCode 78, Subsets: return every subset of a list of different numbers.

Every rung is a real solution. The trace functions feed the figures, so the walks
show what the code really does.
"""


def subsets_every_order(nums):
    """The obvious way: keep adding any unused number, and drop repeated groups."""
    seen = set()
    answers = []

    def grow(path):
        group = tuple(sorted(path))
        if group not in seen:
            seen.add(group)
            answers.append(path)
        for x in nums:
            if x not in path:
                grow(path + [x])

    grow([])
    return answers


def subsets(nums):
    """Ask each number once: in or out. Choose, explore, undo."""
    answers = []
    path = []

    def decide(i):
        if i == len(nums):
            answers.append(path[:])
            return
        path.append(nums[i])  # in
        decide(i + 1)
        path.pop()            # undo
        decide(i + 1)         # out

    decide(0)
    return answers


def subsets_loop(nums):
    """Copy every subset so far and add the new number to the copies."""
    answers = [[]]
    for x in nums:
        answers += [s + [x] for s in answers]
    return answers


def subsets_bits(nums):
    """Count from 0 to 2^n - 1. Each binary digit says if a number is in."""
    n = len(nums)
    answers = []
    for code in range(2 ** n):
        answers.append([
            x for i, x in enumerate(nums)
            if code >> (n - 1 - i) & 1])
    return answers


def subsets_no_copy(nums):
    """The usual bug: saving the path itself instead of a copy."""
    answers = []
    path = []

    def decide(i):
        if i == len(nums):
            answers.append(path)
            return
        path.append(nums[i])
        decide(i + 1)
        path.pop()
        decide(i + 1)

    decide(0)
    return answers


def order_trace(nums):
    """Every list the obvious way builds, in order, with True if it is a new group."""
    seen = set()
    built = []

    def grow(path):
        group = tuple(sorted(path))
        built.append((tuple(path), group not in seen))
        seen.add(group)
        for x in nums:
            if x not in path:
                grow(path + [x])

    grow([])
    return built


def order_count(n):
    """How many lists the obvious way builds for n numbers, by running its loop."""
    used = [False] * n
    built = 0

    def grow():
        nonlocal built
        built += 1
        for i in range(n):
            if not used[i]:
                used[i] = True
                grow()
                used[i] = False

    grow()
    return built


def decide_trace(nums):
    """The steps of subsets(): (kind, i, path) with kind in, save, undo, out."""
    steps = []
    path = []

    def decide(i):
        if i == len(nums):
            steps.append(("save", i, tuple(path)))
            return
        path.append(nums[i])
        steps.append(("in", i, tuple(path)))
        decide(i + 1)
        path.pop()
        steps.append(("undo", i, tuple(path)))
        steps.append(("out", i, tuple(path)))
        decide(i + 1)

    decide(0)
    return steps


def decide_calls(n):
    """Calls subsets() makes for n numbers, by running the same shape."""
    calls = 0

    def decide(i):
        nonlocal calls
        calls += 1
        if i < n:
            decide(i + 1)
            decide(i + 1)

    decide(0)
    return calls

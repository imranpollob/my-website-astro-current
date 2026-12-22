"""LeetCode 90, Subsets II: every different subset of numbers that may repeat.

Every rung is a real solution. The trace functions feed the figures, so the walks
show what the code really does.
"""


def subsets_drop_repeats(nums):
    """The obvious way: in or out for every place, then drop repeated groups."""
    seen = set()
    answers = []
    path = []

    def decide(i):
        if i == len(nums):
            group = sorted(path)
            if tuple(group) not in seen:
                seen.add(tuple(group))
                answers.append(group)
            return
        path.append(nums[i])
        decide(i + 1)
        path.pop()
        decide(i + 1)

    decide(0)
    return answers


def subsets_with_dup(nums):
    """Sort, then: take the number, or leave it and all its copies."""
    nums = sorted(nums)
    n = len(nums)
    answers = []
    path = []

    def decide(i):
        if i == n:
            answers.append(path[:])
            return
        path.append(nums[i])  # take it
        decide(i + 1)
        path.pop()            # leave it
        j = i + 1             # and its copies
        while j < n and nums[j] == nums[i]:
            j += 1
        decide(j)

    decide(0)
    return answers


def subsets_start_index(nums):
    """The same search as a loop: skip equal numbers at the same step."""
    nums = sorted(nums)
    n = len(nums)
    answers = []
    path = []

    def choose(start):
        answers.append(path[:])
        for i in range(start, n):
            if i > start and nums[i] == nums[i - 1]:
                continue
            path.append(nums[i])
            choose(i + 1)
            path.pop()

    choose(0)
    return answers


def subsets_forgot_sort(nums):
    """The usual bug: skipping neighbours without sorting first."""
    n = len(nums)
    answers = []
    path = []

    def decide(i):
        if i == n:
            answers.append(path[:])
            return
        path.append(nums[i])
        decide(i + 1)
        path.pop()
        j = i + 1
        while j < n and nums[j] == nums[i]:
            j += 1
        decide(j)

    decide(0)
    return answers


def drop_trace(nums):
    """Every group the obvious way builds, in order: (taken places, group, is new)."""
    seen = set()
    built = []

    def decide(i, places):
        if i == len(nums):
            group = tuple(nums[k] for k in places)
            key = tuple(sorted(group))
            built.append((places, group, key not in seen))
            seen.add(key)
            return
        decide(i + 1, places + (i,))
        decide(i + 1, places)

    decide(0, ())
    return built


def skip_trace(nums):
    """The steps of subsets_with_dup: (kind, i, path, j). j is where a leave goes."""
    nums = sorted(nums)
    n = len(nums)
    steps = []
    path = []

    def decide(i):
        if i == n:
            steps.append(("save", i, tuple(path), i))
            return
        path.append(nums[i])
        steps.append(("take", i, tuple(path), i + 1))
        decide(i + 1)
        path.pop()
        steps.append(("undo", i, tuple(path), i))
        j = i + 1
        while j < n and nums[j] == nums[i]:
            j += 1
        steps.append(("leave", i, tuple(path), j))
        decide(j)

    decide(0)
    return steps


def drop_calls(nums):
    """Calls subsets_drop_repeats makes, by running its shape."""
    calls = 0

    def decide(i):
        nonlocal calls
        calls += 1
        if i < len(nums):
            decide(i + 1)
            decide(i + 1)

    decide(0)
    return calls


def skip_calls(nums):
    """Calls subsets_with_dup makes: one for every take, every leave, plus the first."""
    return 1 + sum(kind in ("take", "leave") for kind, *_ in skip_trace(nums))

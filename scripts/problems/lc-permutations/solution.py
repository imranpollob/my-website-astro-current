"""LeetCode 46, Permutations: return every order of a list of different numbers.

Every rung is a real solution. The trace functions feed the figures, so the walks
show what the code really does.
"""
from itertools import product


def permute_filter(nums):
    """The obvious way: try any number in any place, keep lists with no repeat."""
    answers = []
    for row in product(nums, repeat=len(nums)):
        if len(set(row)) == len(row):
            answers.append(list(row))
    return answers


def permute(nums):
    """Slip each new number into every gap of every shorter order."""
    orders = [[]]
    for x in nums:
        grown = []
        for p in orders:
            for i in range(len(p) + 1):
                grown.append(p[:i] + [x] + p[i:])
        orders = grown
    return orders


def permute_search(nums):
    """Fill one place at a time with an unused number, then take it back."""
    answers = []
    path = []

    def fill():
        if len(path) == len(nums):
            answers.append(path[:])
            return
        for x in nums:
            if x not in path:
                path.append(x)
                fill()
                path.pop()

    fill()
    return answers


def permute_missing_gap(nums):
    """The usual bug: range(len(p)) leaves out the gap at the end."""
    orders = [[]]
    for x in nums:
        grown = []
        for p in orders:
            for i in range(len(p)):
                grown.append(p[:i] + [x] + p[i:])
        orders = grown
    return orders


def filter_trace(nums):
    """Every list the obvious way builds, in order, with True if it is kept."""
    return [(row, len(set(row)) == len(row)) for row in product(nums, repeat=len(nums))]


def grow_rounds(nums):
    """The rounds of permute(): for each number, (number, [(parent, gap, child)])."""
    orders = [[]]
    rounds = []
    for x in nums:
        made = []
        for p in orders:
            for i in range(len(p) + 1):
                made.append((tuple(p), i, tuple(p[:i] + [x] + p[i:])))
        orders = [list(child) for _, _, child in made]
        rounds.append((x, made))
    return rounds


def search_trace(nums):
    """The steps of permute_search(): (kind, x, path), kind in pick, save, undo."""
    steps = []
    path = []

    def fill():
        if len(path) == len(nums):
            steps.append(("save", None, tuple(path)))
            return
        for x in nums:
            if x not in path:
                path.append(x)
                steps.append(("pick", x, tuple(path)))
                fill()
                path.pop()
                steps.append(("undo", x, tuple(path)))

    fill()
    return steps


def filter_count(n):
    """Lists the obvious way builds for n numbers, by running its loop."""
    return sum(1 for _ in product(range(n), repeat=n))


def grow_count(n):
    """Lists permute() builds for n numbers, counting every round."""
    return sum(len(made) for _, made in grow_rounds(list(range(n))))


def search_calls(n):
    """Calls to fill() for n numbers: the first one plus one per pick."""
    return 1 + sum(kind == "pick" for kind, _, _ in search_trace(list(range(n))))

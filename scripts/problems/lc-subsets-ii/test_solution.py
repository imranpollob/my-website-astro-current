import random
from itertools import combinations
from math import comb

from solution import (drop_calls, drop_trace, skip_calls, skip_trace, subsets_drop_repeats,
                      subsets_forgot_sort, subsets_start_index, subsets_with_dup)

RUNGS = [subsets_drop_repeats, subsets_with_dup, subsets_start_index]


def norm(answer):
    return sorted(tuple(sorted(s)) for s in answer)


def oracle(nums):
    return sorted({tuple(sorted(c)) for r in range(len(nums) + 1) for c in combinations(nums, r)})


def check(nums):
    want = oracle(nums)
    for f in RUNGS:
        given = list(nums)
        got = f(given)
        assert norm(got) == want, (f.__name__, nums)  # also proves no group is listed twice
        assert given == list(nums), (f.__name__, "changed its input")


def test_official_examples():
    assert norm(subsets_with_dup([1, 2, 2])) == norm([[], [1], [1, 2], [1, 2, 2], [2], [2, 2]])
    assert norm(subsets_with_dup([0])) == [(), (0,)]
    check([1, 2, 2])
    check([0])


def test_own_examples_and_edges():
    for nums in ([3, 8, 3], [3, 3, 8], [8, 3, 3], [3, 3, 3], [5], [-10, 10, -10],
                 [-1, -1, 0, 0], [4, 1, 4, 4, 1], [2, 1, 2, 1, 2], [9, 7, 4]):
        check(nums)


def test_largest_input():
    check([7] * 10)
    check([1, 1, 2, 2, 3, 3, 4, 4, 5, 5])
    check(list(range(-5, 5)))


def test_random():
    rng = random.Random(90)
    for _ in range(3000):
        pool = rng.choice([range(-1, 2), range(-3, 4), range(-10, 11)])
        check([rng.choice(pool) for _ in range(rng.randint(1, 8))])
    for _ in range(100):
        check([rng.randint(-10, 10) for _ in range(10)])


def test_cards_obvious_way():
    built = drop_trace([3, 8, 3])
    assert [g for _, g, _ in built] == [(3, 8, 3), (3, 8), (3, 3), (3,), (8, 3), (8,), (3,), ()]
    assert [new for *_, new in built] == [True, True, True, True, False, True, False, True]


def test_cards_walk():
    steps = skip_trace([3, 8, 3])
    saves = [p for k, _, p, _ in steps if k == "save"]
    assert saves == [(3, 3, 8), (3, 3), (3, 8), (3,), (8,), ()]
    assert subsets_with_dup([3, 8, 3]) == [list(p) for p in saves]
    assert [(k, i, j) for k, i, _, j in steps if k == "leave"] == [
        ("leave", 2, 3), ("leave", 1, 2), ("leave", 2, 3), ("leave", 0, 2), ("leave", 2, 3)]
    kinds = [k for k, *_ in steps]
    assert kinds == ["take", "take", "take", "save", "undo", "leave", "save", "undo", "leave",
                     "take", "save", "undo", "leave", "save",
                     "undo", "leave", "take", "save", "undo", "leave", "save"]


def test_cards_bug():
    got = subsets_forgot_sort([3, 8, 3])
    assert got == [[3, 8, 3], [3, 8], [3, 3], [3], [8, 3], [8], [3], []]
    assert len(got) == 8 and len(set(norm(got))) == 6
    assert norm(subsets_forgot_sort([3, 3, 8])) == oracle([3, 3, 8])


def test_cards_costs():
    pairs = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5]
    for nums, answers in (([7] * 10, 11), (pairs, 243), (list(range(10)), 1024)):
        assert drop_calls(nums) == 2047
        assert len(drop_trace(nums)) == 1024
        assert len(subsets_with_dup(nums)) == answers
        assert skip_calls(nums) == 2 * answers - 1
    assert (skip_calls([7] * 10), skip_calls(pairs), skip_calls(list(range(10)))) == (21, 485, 2047)
    assert comb(10, 5) == 252
    assert sum(g == (7,) * 5 for _, g, _ in drop_trace([7] * 10)) == 252
    assert len(subsets_with_dup([3, 3, 3])) == 4
    assert len(subsets_with_dup([5, 5])) == 3


def test_why_counts():
    """A subset is set by how many copies of each value it holds."""
    got = subsets_with_dup([3, 8, 3])
    assert sorted((s.count(3), s.count(8)) for s in got) == [(a, b) for a in range(3) for b in range(2)]

import random
from itertools import permutations
from math import factorial

from solution import (filter_count, filter_trace, grow_count, grow_rounds, permute, permute_filter,
                      permute_missing_gap, permute_search, search_calls, search_trace)

RUNGS = [permute_filter, permute, permute_search]


def norm(answer):
    return sorted(tuple(p) for p in answer)


def check(nums):
    want = norm(permutations(nums))
    for f in RUNGS:
        given = list(nums)
        got = f(given)
        assert norm(got) == want, (f.__name__, nums)
        assert len(got) == factorial(len(nums)) == len(set(norm(got)))
        assert given == list(nums), "input changed"


def test_official_examples():
    want = [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]
    for f in RUNGS:
        assert norm(f([1, 2, 3])) == norm(want)
        assert norm(f([0, 1])) == [(0, 1), (1, 0)]
        assert f([1]) == [[1]]


def test_own_examples_and_edges():
    for nums in ([5, 7, 8], [5, 7], [5], [-10, 10], [-3, 0, 4], [8, 7, 5], [-10, -7, -3, 0, 4, 10]):
        check(nums)


def test_random():
    rng = random.Random(46)
    for _ in range(1500):
        check(rng.sample(range(-10, 11), rng.randint(1, 6)))


def test_filter_trace_shown():
    built = filter_trace([5, 7, 8])
    assert len(built) == 27
    assert [r for r, _ in built[:3]] == [(5, 5, 5), (5, 5, 7), (5, 5, 8)]
    assert [r for r, keep in built if keep] == [tuple(p) for p in permutations([5, 7, 8])]
    assert [keep for r, keep in built if r[:2] == (5, 5)] == [False] * 3
    assert [r for r, keep in built[:9] if keep] == [(5, 7, 8), (5, 8, 7)]


def test_grow_walk_shown():
    rounds = grow_rounds([5, 7, 8])
    assert [[c for _, _, c in made] for _, made in rounds] == [
        [(5,)],
        [(7, 5), (5, 7)],
        [(8, 7, 5), (7, 8, 5), (7, 5, 8), (8, 5, 7), (5, 8, 7), (5, 7, 8)]]
    assert [(p, i) for p, i, _ in rounds[2][1]] == [((7, 5), 0), ((7, 5), 1), ((7, 5), 2),
                                                    ((5, 7), 0), ((5, 7), 1), ((5, 7), 2)]
    assert [list(c) for _, _, c in rounds[-1][1]] == permute([5, 7, 8])


def test_search_walk_shown():
    steps = search_trace([5, 7, 8])
    assert [p for k, _, p in steps if k == "save"] == [
        (5, 7, 8), (5, 8, 7), (7, 5, 8), (7, 8, 5), (8, 5, 7), (8, 7, 5)]
    assert [(k, x) for k, x, _ in steps[:9]] == [
        ("pick", 5), ("pick", 7), ("pick", 8), ("save", None),
        ("undo", 8), ("undo", 7), ("pick", 8), ("pick", 7), ("save", None)]
    assert [(k, x) for k, x, _ in steps[9:13]] == [("undo", 7), ("undo", 8), ("undo", 5), ("pick", 7)]


def test_missing_gap_bug():
    for nums in ([5], [5, 7, 8], [0, 1]):
        assert permute_missing_gap(nums) == []


def test_counts_shown():
    assert [factorial(n) for n in range(1, 7)] == [1, 2, 6, 24, 120, 720]
    assert filter_count(3) == 27 and filter_count(6) == 46_656
    assert grow_count(6) == sum(factorial(k) for k in range(1, 7)) == 873
    assert search_calls(6) == sum(factorial(6) // factorial(6 - k) for k in range(7)) == 1_957
    assert 46_656 - 720 == 45_936

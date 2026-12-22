import itertools
import random
from collections import Counter
from math import comb

import pytest

from solution import (calls, combination_sum2, combination_sum2_every_choice, combination_sum2_forward,
                      combination_sum2_skip_past_zero, groups_up_to, trace)

RUNGS = [combination_sum2_every_choice, combination_sum2_forward, combination_sum2]
FAST = [combination_sum2_forward, combination_sum2]
EX = [3, 1, 5, 3, 4]        # the numbers on the cards
SEVEN = 7


def norm(groups):
    """Order of groups and of numbers inside a group does not matter."""
    return sorted(tuple(sorted(g)) for g in groups)


def brute(candidates, target):
    """Independent check: every combination of places, repeats merged."""
    out = set()
    for size in range(1, len(candidates) + 1):
        for places in itertools.combinations(range(len(candidates)), size):
            if sum(candidates[p] for p in places) == target:
                out.add(tuple(sorted(candidates[p] for p in places)))
    return sorted(out)


def check(got, candidates, target):
    assert len(norm(got)) == len(set(norm(got))), "a group twice"
    have = Counter(candidates)
    for group in got:
        assert sum(group) == target
        assert not Counter(group) - have, "a number used more often than it appears"


# ---------- official examples ----------
@pytest.mark.parametrize("cands, target, want", [
    ([10, 1, 2, 7, 6, 1, 5], 8, [[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]),
    ([2, 5, 2, 1, 2], 5, [[1, 2, 2], [5]]),
])
def test_official(cands, target, want):
    for f in RUNGS:
        assert norm(f(list(cands), target)) == norm(want), f.__name__


# ---------- our examples and the cards ----------
def test_main_example():
    for f in RUNGS:
        assert norm(f(EX, SEVEN)) == [(1, 3, 3), (3, 4)]
    assert brute(EX, SEVEN) == [(1, 3, 3), (3, 4)]


def test_obvious_way_card():
    """32 ways, three of them add to seven, two groups."""
    hits = [p for size in range(6) for p in itertools.combinations(range(5), size)
            if sum(EX[i] for i in p) == SEVEN]
    assert 2 ** len(EX) == 32 and len(hits) == 3
    assert sorted(tuple(EX[i] for i in p) for p in hits) == [(3, 1, 3), (3, 4), (3, 4)]


def test_quiz_card():
    for f in RUNGS:
        assert f([2, 2, 2], 4) == [[2, 2]]


def test_watch_out_bug():
    assert combination_sum2_skip_past_zero(EX, SEVEN) == [[3, 4]]
    assert combination_sum2(EX, SEVEN) == [[1, 3, 3], [3, 4]]


# ---------- edge cases ----------
def test_edges():
    for f in RUNGS:
        assert f([2], 1) == []
        assert f([5], 5) == [[5]]
        assert f([5], 10) == []                      # each place only once
        assert f([5, 5], 10) == [[5, 5]]
        assert f([7, 8], 5) == []
        assert f([1, 1, 1], 30) == []
        assert f([30], 30) == [[30]]
        assert f([50, 50], 30) == []


def test_hundred_equal_numbers():
    assert combination_sum2([1] * 100, 30) == [[1] * 30]
    assert calls([1] * 100, 30, "skip") == 31


def test_input_not_changed():
    for f in RUNGS:
        cands = list(EX)
        f(cands, SEVEN)
        assert cands == EX


# ---------- the walk ----------
def test_trace_walk():
    nums = sorted(EX)
    ev = [(k, tuple(nums[i] for i in p), r) for k, p, r in trace(EX, SEVEN)]
    assert ev == [
        ("place", (1,), 6), ("place", (1, 3), 3), ("place", (1, 3, 3), 0), ("found", (1, 3, 3), 0),
        ("undo", (1, 3, 3), 0), ("undo", (1, 3), 3), ("skip", (1, 3), 3),
        ("place", (1, 4), 2), ("dead", (1, 4), 2), ("undo", (1, 4), 2),
        ("place", (1, 5), 1), ("dead", (1, 5), 1), ("undo", (1, 5), 1), ("undo", (1,), 6),
        ("place", (3,), 4), ("place", (3, 3), 1), ("dead", (3, 3), 1), ("undo", (3, 3), 1),
        ("place", (3, 4), 0), ("found", (3, 4), 0), ("undo", (3, 4), 0), ("undo", (3,), 4),
        ("skip", (3,), 4),
        ("place", (4,), 3), ("dead", (4,), 3), ("undo", (4,), 3),
        ("place", (5,), 2), ("dead", (5,), 2), ("undo", (5,), 2),
    ]
    assert 1 + sum(k == "place" for k, *_ in ev) == 11 == calls(EX, SEVEN, "skip")


# ---------- cost cards ----------
def test_cost_numbers():
    assert calls(EX, SEVEN, "forward") == 14
    ones = [1] * 10
    assert calls(ones, 5, "choice") == 2047 == 2 ** 11 - 1
    assert calls(ones, 5, "forward") == 638 == sum(comb(10, k) for k in range(6))
    assert calls(ones, 5, "skip") == 6
    assert combination_sum2(ones, 5) == [[1] * 5]
    assert 2 ** 100 > 10 ** 30                       # "more than a million trillion trillion"


def test_never_more_than_28629_calls():
    assert groups_up_to(30) == 28_629
    rng = random.Random(400)
    for _ in range(60):
        cands = [rng.choice((rng.randint(1, 6), rng.randint(1, 30), rng.randint(1, 50))) for _ in range(100)]
        assert calls(cands, 30, "skip") <= groups_up_to(30)
    hardest = [v for v in range(1, 31) for _ in range(30 // v)]
    assert calls(hardest, 30, "skip") == 28_629      # 111 numbers reaches it exactly
    assert calls(sorted(hardest)[:100], 30, "skip") <= 28_629


# ---------- random cases against the brute force ----------
def test_random_all_rungs():
    rng = random.Random(40)
    repeats = 0
    for _ in range(2500):
        n = rng.randint(1, 9)
        cands = [rng.randint(1, rng.choice((3, 6, 12))) for _ in range(n)]
        target = rng.randint(1, 18)
        want = brute(cands, target)
        repeats += len(set(cands)) < n
        for f in RUNGS:
            got = f(list(cands), target)
            assert norm(got) == want, (f.__name__, cands, target)
            check(got, cands, target)
    assert repeats > 1000


def test_random_bigger_fast_rungs():
    rng = random.Random(41)
    for _ in range(300):
        cands = [rng.randint(1, 10) for _ in range(rng.randint(10, 14))]
        target = rng.randint(5, 30)
        want = brute(cands, target)
        for f in FAST:
            got = f(list(cands), target)
            assert norm(got) == want, (f.__name__, cands, target)
            check(got, cands, target)

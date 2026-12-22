import random
from itertools import combinations

import pytest

from solution import (can_form, can_form_by_groups, can_form_no_filter, group_result, groups_holding,
                      merge, sweep_trace)

RUNGS = [can_form_by_groups, can_form]

ROWS = [[2, 5, 1], [9, 4, 8], [6, 2, 3], [1, 4, 2], [3, 1, 8]]
NO_ROWS = ROWS[:4] + [[3, 1, 7]]
TARGET = [6, 5, 8]


def brute(triplets, target):
    """Independent check: the literal operation. Search every state reachable by choosing i != j
    and overwriting row j, and ask whether the target is ever one of the rows."""
    start = tuple(tuple(r) for r in triplets)
    goal = tuple(target)
    seen, todo = {start}, [start]
    while todo:
        state = todo.pop()
        if goal in state:
            return True
        for i in range(len(state)):
            for j in range(len(state)):
                if i == j:
                    continue
                new = tuple(max(a, b) for a, b in zip(state[i], state[j]))
                if new == state[j]:
                    continue
                nxt = state[:j] + (new,) + state[j + 1:]
                if nxt not in seen:
                    seen.add(nxt)
                    todo.append(nxt)
    return False


# ---------- official examples ----------
@pytest.mark.parametrize("rows, target, want", [
    ([[2, 5, 3], [1, 8, 4], [1, 7, 5]], [2, 7, 5], True),
    ([[3, 4, 5], [4, 5, 6]], [3, 2, 5], False),
    ([[2, 5, 3], [2, 3, 4], [1, 2, 5], [5, 2, 3]], [5, 5, 5], True),
])
def test_official(rows, target, want):
    for f in RUNGS:
        assert f(rows, target) is want, f.__name__
    assert brute(rows, target) is want


# ---------- our examples ----------
def test_main_examples():
    for f in RUNGS + [brute]:
        assert f(ROWS, TARGET) is True, f.__name__
        assert f(NO_ROWS, TARGET) is False, f.__name__


def test_one_number_flips_the_answer():
    diffs = [(i, k) for i in range(5) for k in range(3) if ROWS[i][k] != NO_ROWS[i][k]]
    assert diffs == [(4, 2)] and ROWS[4][2] == 8 and NO_ROWS[4][2] == 7


def test_no_twin_still_holds_every_target_number():
    assert [any(r[k] == TARGET[k] for r in NO_ROWS) for k in range(3)] == [True] * 3
    assert [i for i, r in enumerate(NO_ROWS) if r[2] == 8] == [1]  # only the row with the nine


# ---------- edge cases ----------
@pytest.mark.parametrize("rows, target, want", [
    ([[4, 4, 4]], [4, 4, 4], True),                         # one row, no merge needed
    ([[4, 4, 3]], [4, 4, 4], False),                        # one row, nothing to merge with
    ([[9, 9, 9], [4, 4, 4]], [4, 4, 4], True),              # target already there
    ([[4, 4, 1], [1, 1, 4]], [4, 4, 4], True),              # one row supplies two places
    ([[4, 5, 1], [5, 4, 4]], [4, 4, 4], False),             # numbers only inside too-big rows
    ([[2, 5, 4], [4, 4, 1]], [4, 4, 4], False),             # a single overshooting place is enough
    ([[1000, 1000, 1000]], [1000, 1000, 1000], True),
    ([[1, 1, 1]], [1000, 1000, 1000], False),
])
def test_edges(rows, target, want):
    for f in RUNGS + [brute]:
        assert f(rows, target) is want, (f.__name__, rows, target)


def test_longest_input():
    n = 100_000
    assert can_form([[1, 1, 1]] * (n - 1) + [[5, 5, 5]], [5, 5, 5]) is True
    assert can_form([[1, 1, 1]] * n, [5, 5, 5]) is False


# ---------- what the cards show ----------
def test_merge_rule():
    assert merge([2, 5, 1], [6, 2, 3]) == [6, 5, 3]


def test_by_hand():
    third = merge(ROWS[0], ROWS[2])
    assert third == [6, 5, 3]
    assert merge(ROWS[4], third) == TARGET


def test_order_does_not_matter():
    a = merge(ROWS[2], ROWS[0])
    assert a == [6, 5, 3] and merge(ROWS[4], a) == [6, 5, 8]
    b = merge(ROWS[0], ROWS[4])
    assert b == [3, 5, 8] and merge(ROWS[2], b) == [6, 5, 8]


def test_groups_shown():
    assert group_result(ROWS, [0]) == [2, 5, 1]
    assert group_result(ROWS, [0, 1]) == [9, 5, 8]
    assert group_result(ROWS, [0, 2, 4]) == TARGET


def test_groups_holding_the_bad_row():
    assert groups_holding(5, 1) == (16, 31)
    for k in range(1, 6):
        for g in combinations(range(5), k):
            if 1 in g:
                assert group_result(ROWS, g)[0] == 9 != TARGET[0]


def test_group_counts():
    assert [2 ** n - 1 for n in range(3, 9)] == [7, 15, 31, 63, 127, 255]
    assert 2 ** 10 - 1 == 1023
    assert 2 ** 50 - 1 == 1_125_899_906_842_623


def test_sweep_yes():
    assert sweep_trace(ROWS, TARGET) == [
        (0, True, [2, 5, 1]), (1, False, [2, 5, 1]), (2, True, [6, 5, 3]),
        (3, True, [6, 5, 3]), (4, True, [6, 5, 8])]


def test_sweep_no():
    assert sweep_trace(NO_ROWS, TARGET) == [
        (0, True, [2, 5, 1]), (1, False, [2, 5, 1]), (2, True, [6, 5, 3]),
        (3, True, [6, 5, 3]), (4, True, [6, 5, 7])]


# ---------- the watch out ----------
def test_bug():
    assert can_form_no_filter(NO_ROWS, TARGET) is True
    assert can_form(NO_ROWS, TARGET) is False and brute(NO_ROWS, TARGET) is False


# ---------- random: every rung against the literal operation ----------
def make(rng, n, hi):
    rows = [[rng.randint(1, hi) for _ in range(3)] for _ in range(n)]
    if rng.random() < 0.6:
        # aim near something reachable, so both answers come up often
        group = rng.sample(range(n), rng.randint(1, n))
        target = group_result(rows, group)
        if rng.random() < 0.3:
            k = rng.randrange(3)
            target[k] = max(1, target[k] + rng.choice([-1, 1]))
    else:
        target = [rng.randint(1, hi) for _ in range(3)]
    return rows, target


def test_random_against_the_operation():
    rng = random.Random(1899)
    yes = no = bug = 0
    for _ in range(3000):
        rows, target = make(rng, rng.randint(1, 4), rng.choice([2, 3, 4, 9]))
        want = brute(rows, target)
        yes, no = yes + want, no + (not want)
        bug += can_form_no_filter(rows, target) != want
        for f in RUNGS:
            assert f(rows, target) is want, (f.__name__, rows, target)
    assert yes > 500 and no > 500 and bug > 0


def test_random_larger():
    rng = random.Random(106)
    for _ in range(1500):
        rows, target = make(rng, rng.randint(5, 10), rng.choice([3, 5, 1000]))
        assert can_form(rows, target) is can_form_by_groups(rows, target), (rows, target)

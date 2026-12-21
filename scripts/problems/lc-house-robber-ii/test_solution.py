import random
import sys
from itertools import combinations
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solution import (line_table, lucas, rob, rob_as_a_line, rob_brute, rob_line, rob_one_house_bug,  # noqa: E402
                      rob_tables, safe_sets, street_plan, table_trace, two_trace)

RUNGS = [rob_brute, rob_tables, rob]
CIRCLE = [6, 2, 3, 2, 7]  # the example the short walks through


def check(nums):
    """Independent check: try every set of houses, with the circle's neighbour pairs spelled out."""
    n = len(nums)
    pairs = [(i, i + 1) for i in range(n - 1)] + ([(n - 1, 0)] if n >= 3 else [])
    best = 0
    for size in range(n + 1):
        for chosen in combinations(range(n), size):
            s = set(chosen)
            if n == 1 or all(not (a in s and b in s) for a, b in pairs):
                best = max(best, sum(nums[i] for i in chosen))
    return best


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([2, 3, 2], 3), ([1, 2, 3, 1], 4), ([1, 2, 3], 3)])
def test_official(nums, want):
    for f in RUNGS:
        assert f(nums) == want, f.__name__
    assert check(nums) == want


# ---------- our example ----------
def test_main_example():
    for f in RUNGS:
        assert f(CIRCLE) == 10
    assert check(CIRCLE) == 10


def test_line_answer_is_illegal_on_a_circle():
    assert rob_as_a_line(CIRCLE) == 16          # 6 + 3 + 7, but houses 0 and 4 are neighbours
    assert CIRCLE[0] + CIRCLE[2] + CIRCLE[4] == 16
    assert rob(CIRCLE) == 10 < 16


def test_problem_card_picks():
    assert CIRCLE[0] + CIRCLE[1] == 8           # next door: alarm
    assert CIRCLE[4] + CIRCLE[0] == 13          # first and last: alarm
    assert CIRCLE[2] + CIRCLE[4] == 10          # safe, and the answer


def test_street_one_trace():
    one = CIRCLE[1:]                            # skip the first house
    assert one == [2, 3, 2, 7]
    best, steps = table_trace(one)
    assert best == [0, 2, 3, 4, 10]
    assert steps == {1: (0, 2, "take"), 2: (2, 3, "take"), 3: (3, 4, "take"), 4: (4, 10, "take")}
    assert street_plan(one) == [1, 3] and one[1] + one[3] == 10
    assert line_table(one) == rob_line(one) == 10


def test_street_two_trace():
    two = CIRCLE[:-1]                           # skip the last house
    assert two == [6, 2, 3, 2]
    best, steps = table_trace(two)
    assert best == [0, 6, 6, 9, 9]
    assert steps == {1: (0, 6, "take"), 2: (6, 2, "skip"), 3: (6, 9, "take"), 4: (9, 8, "skip")}
    assert street_plan(two) == [0, 2] and two[0] + two[2] == 9
    assert line_table(two) == rob_line(two) == 9


def test_two_numbers_trace():
    assert two_trace(CIRCLE[1:]) == [(0, 0), (0, 2), (2, 3), (3, 4), (4, 10)]
    assert two_trace(CIRCLE[:-1]) == [(0, 0), (0, 6), (6, 6), (6, 9), (9, 9)]


def test_both_streets_differ_and_best_wins():
    assert max(rob_line(CIRCLE[1:]), rob_line(CIRCLE[:-1])) == 10 != min(rob_line(CIRCLE[1:]), rob_line(CIRCLE[:-1])) == 9


# ---------- the safe sets for the brute force cards ----------
def test_safe_sets_five_houses():
    sets = safe_sets(5)
    assert len(sets) == lucas(5) == 11
    assert () in sets and (0, 2) in sets and (2, 4) in sets and (1, 4) in sets
    assert (0, 4) not in sets and (0, 1) not in sets
    totals = sorted((sum(CIRCLE[i] for i in s) for s in sets), reverse=True)
    assert totals[0] == 10 and totals[1] == 9


def test_lucas_counts():
    assert [lucas(n) for n in range(1, 9)] == [1, 3, 4, 7, 11, 18, 29, 47]
    for n in range(2, 13):
        assert len(safe_sets(n)) == lucas(n)
    assert lucas(10) == 123 and lucas(20) == 15127
    assert lucas(100) == 792070839848372253127


# ---------- edge cases ----------
def test_one_house():
    for f in RUNGS:
        assert f([5]) == 5 and f([0]) == 0 and f([1000]) == 1000, f.__name__
    assert rob_one_house_bug([5]) == 0          # both streets are empty
    assert safe_sets(1) == [(), (0,)]


def test_two_and_three_houses():
    for f in RUNGS:
        assert f([3, 9]) == 9 and f([9, 3]) == 9 and f([4, 4]) == 4, f.__name__
        assert f([5, 1, 4]) == 5 and f([1, 1, 7]) == 7, f.__name__
    assert rob_one_house_bug([3, 9]) == 9


def test_zeros():
    for f in RUNGS:
        assert f([0] * 7) == 0, f.__name__
        assert f([0, 5, 0]) == 5, f.__name__


def test_largest_input():
    assert rob([1000] * 100) == 50_000
    assert rob([1000] * 99) == 49_000
    assert rob([0, 1000] * 50) == 50_000
    assert rob_tables([1000] * 100) == 50_000
    assert rob([1000] + [0] * 98 + [1000]) == 1000     # the two ends are neighbours


def test_every_rung_takes_one_end_at_most():
    assert rob([9, 1, 1, 9]) == 10                      # not 18: the ends are neighbours
    assert rob([9, 1, 1, 1, 9]) == 10


# ---------- random: every rung against the independent check ----------
def test_random_against_check():
    rng = random.Random(213)
    for _ in range(1500):
        n = rng.randint(1, 10)
        top = rng.choice([3, 20, 1000])
        nums = [rng.randint(0, top) for _ in range(n)]
        want = check(nums)
        for f in RUNGS:
            assert f(nums) == want, (f.__name__, nums)


def test_random_fast_rungs_agree_at_scale():
    rng = random.Random(1)
    for _ in range(1000):
        n = rng.randint(1, 100)
        nums = [rng.randint(0, 1000) for _ in range(n)]
        assert rob(nums) == rob_tables(nums)
        if n >= 2:
            assert rob(nums) >= rob_line(nums[1:]) and rob(nums) >= rob_line(nums[:-1])
            assert rob(nums) <= rob_as_a_line(nums)


def test_random_brute_vs_fast_bigger():
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(11, 14)
        nums = [rng.randint(0, 1000) for _ in range(n)]
        assert rob_brute(nums) == rob(nums)

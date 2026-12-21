import itertools
import random

import pytest

from solution import (best_plan, every_other, greedy_biggest, plain_calls, plain_calls_total, rob, rob_memo,
                      rob_plain, rob_table, rob_wrong, safe_plans, table_trace, two_trace)

RUNGS = [rob_plain, rob_memo, rob_table, rob]
FAST = [rob_memo, rob_table, rob]
STREET = [6, 8, 7, 1, 2, 9, 4]  # the example the short walks through


def brute(nums):
    """Independent check: try every set of houses with no two neighbours."""
    n = len(nums)
    best = 0
    for mask in range(1 << n):
        if mask & (mask >> 1):
            continue
        best = max(best, sum(nums[i] for i in range(n) if mask >> i & 1))
    return best


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([1, 2, 3, 1], 4), ([2, 7, 9, 3, 1], 12)])
def test_official(nums, want):
    for f in RUNGS:
        assert f(nums) == want, f.__name__


# ---------- edge cases from The rules ----------
def test_one_house():
    for f in RUNGS:
        assert f([5]) == 5, f.__name__
        assert f([0]) == 0, f.__name__
        assert f([400]) == 400, f.__name__


def test_two_houses_take_the_bigger():
    for f in RUNGS:
        assert f([3, 9]) == 9 and f([9, 3]) == 9 and f([4, 4]) == 4, f.__name__


def test_all_zero():
    for f in RUNGS:
        assert f([0] * 6) == 0, f.__name__


def test_largest_input():
    # 100 houses of 400: rob every other house, 50 * 400
    for f in FAST:
        assert f([400] * 100) == 20_000, f.__name__
    assert rob([400] * 99) == 50 * 400
    assert rob([0, 400] * 50) == 20_000


def test_first_and_last_both_taken_when_best():
    for f in RUNGS:
        assert f([9, 1, 9]) == 18, f.__name__


# ---------- the numbers on the cards ----------
def test_example_street():
    for f in RUNGS:
        assert f(STREET) == 22, f.__name__
    assert brute(STREET) == 22
    assert best_plan(STREET) == [0, 2, 5]
    assert sum(STREET[i] for i in best_plan(STREET)) == 22


def test_problem_card_alarm_and_safe_pair():
    # houses two and three are neighbours (15 dollars, alarm); houses one and three are safe (13 dollars)
    assert STREET[1] + STREET[2] == 15
    assert STREET[0] + STREET[2] == 13


def test_think_first_traps():
    total, picked = greedy_biggest(STREET)
    assert (total, picked) == (18, [1, 3, 5])      # 8 + 1 + 9
    assert every_other(STREET) == 19               # houses one, three, five, seven: 6 + 7 + 2 + 4
    assert sum(STREET[0::2]) == 19 and sum(STREET[1::2]) == 18
    assert 22 > 19 > 18


def test_think_first_last_house():
    # rob house seven: houses 1 to 5 are open (best 15) and 4 is added: 19
    # skip house seven: houses 1 to 6 are open (best 22)
    best, steps = table_trace(STREET)
    assert best[5] + STREET[6] == 19 and best[6] == 22


def test_walk_table():
    best, steps = table_trace(STREET)
    assert best == [0, 6, 8, 13, 13, 15, 22, 22]
    assert steps == {1: (0, 6, "rob"), 2: (6, 8, "rob"), 3: (8, 13, "rob"), 4: (13, 9, "skip"),
                     5: (13, 15, "rob"), 6: (15, 22, "rob"), 7: (22, 19, "skip")}


def test_two_numbers_trace():
    assert two_trace(STREET) == [(0, 0), (0, 6), (6, 8), (8, 13), (13, 13), (13, 15), (15, 22), (22, 22)]


def test_cost_card_calls():
    c = plain_calls(7)
    assert c == [8, 13, 8, 5, 3, 2, 1, 1]
    assert c[7] == 1 and c[6] == 1 and c[5] == 2 and c[4] == 3 and c[3] == 5 and c[2] == 8
    assert sum(c) == plain_calls_total(7) == 41
    assert plain_calls_total(100) > 10**21
    assert plain_calls_total(100) == 1_146_295_688_027_634_168_201


def test_rules_card_plan_count():
    assert safe_plans(7) == 34
    assert safe_plans(100) == 927_372_692_193_078_999_176
    for n in range(0, 14):
        assert safe_plans(n) == sum(1 for m in range(1 << n) if not m & (m >> 1))


def test_quiz_numbers():
    best, _ = table_trace(STREET)
    # rob house seven: houses one to five are open
    assert best[5] == 15
    # one house of five dollars
    assert rob([5]) == 5


def test_watch_out_bug():
    assert rob_wrong(STREET) == 37 == sum(STREET) != rob(STREET)
    assert rob_wrong([5]) == 5
    assert rob_wrong([1, 2, 3, 1]) == 7 != 4


# ---------- random cases against the brute force ----------
def test_random_against_brute():
    rng = random.Random(198)
    for _ in range(1500):
        n = rng.randint(1, 14)
        nums = [rng.randint(0, 400) for _ in range(n)]
        want = brute(nums)
        for f in RUNGS:
            assert f(nums) == want, (f.__name__, nums)
        assert sum(nums[i] for i in best_plan(nums)) == want


def test_random_small_values_and_ties():
    rng = random.Random(7)
    for _ in range(1500):
        n = rng.randint(1, 12)
        nums = [rng.randint(0, 3) for _ in range(n)]
        want = brute(nums)
        for f in RUNGS:
            assert f(nums) == want, (f.__name__, nums)


def test_random_long_fast_rungs_agree():
    rng = random.Random(42)
    for _ in range(1200):
        n = rng.randint(1, 100)
        nums = [rng.randint(0, 400) for _ in range(n)]
        want = rob(nums)
        assert rob_memo(nums) == rob_table(nums) == want
        assert want <= sum(nums)
        if n <= 20:
            assert rob_plain(nums) == want


def test_exhaustive_tiny():
    for n in range(1, 6):
        for nums in itertools.product(range(0, 4), repeat=n):
            assert rob(list(nums)) == brute(list(nums)), nums


def test_greedy_is_not_always_right():
    # the biggest-first trap really fails on the short's street, and is a valid plan
    total, picked = greedy_biggest(STREET)
    assert all(b - a > 1 for a, b in zip(picked, picked[1:]))
    assert total < rob(STREET)

import itertools
import random
from math import comb

import pytest

from solution import (all_ways, climb_memo, climb_off_by_one, climb_plain, climb_stairs, climb_table,
                      plain_calls, plain_calls_total, table_trace, two_trace)

RUNGS = [climb_plain, climb_memo, climb_table, climb_stairs]
FAST = [climb_memo, climb_table, climb_stairs]


def brute(n):
    """Independent check: try every sequence of moves of length 1..n over {1, 2}."""
    total = 0
    for length in range(1, n + 1):
        for moves in itertools.product((1, 2), repeat=length):
            if sum(moves) == n:
                total += 1
    return total


def by_formula(n):
    """Independent check: choose which of the k + (n - 2k) moves are twos."""
    return sum(comb(n - k, k) for k in range(n // 2 + 1))


# ---------- official examples ----------
@pytest.mark.parametrize("n, want", [(2, 2), (3, 3)])
def test_official(n, want):
    for f in RUNGS:
        assert f(n) == want, f.__name__


# ---------- edge cases from The rules ----------
def test_one_stair():
    for f in RUNGS:
        assert f(1) == 1, f.__name__


def test_largest_input():
    # n = 45 is the biggest input; the answer is 1,836,311,903, under 2**31 - 1
    for f in FAST:
        assert f(45) == 1_836_311_903, f.__name__
    assert 1_836_311_903 < 2**31 - 1
    assert by_formula(45) == 1_836_311_903


def test_the_ground_is_one_way():
    # the rungs stand on stair 0 with one way, and never need n = 0 as an input
    assert climb_plain(0) == climb_memo(0) == climb_table(0) == 1


# ---------- the numbers on the cards ----------
def test_problem_card_four_stairs():
    ways = all_ways(4)
    assert ways == [[1, 1, 1, 1], [1, 1, 2], [1, 2, 1], [2, 1, 1], [2, 2]]
    assert len(ways) == 5 == brute(4)
    # think-first card: grouped by the last move
    ends_one = [w for w in ways if w[-1] == 1]
    ends_two = [w for w in ways if w[-1] == 2]
    assert len(ends_one) == 3 == climb_stairs(3)
    assert len(ends_two) == 2 == climb_stairs(2)
    assert sorted(w[:-1] for w in ends_one) == sorted(all_ways(3))
    assert sorted(w[:-1] for w in ends_two) == sorted(all_ways(2))


def test_main_example_six_stairs():
    for f in RUNGS:
        assert f(6) == 13
    ways, reads = table_trace(6)
    assert ways == [1, 1, 2, 3, 5, 8, 13]
    assert reads == {2: (1, 0), 3: (2, 1), 4: (3, 2), 5: (4, 3), 6: (5, 4)}
    assert len(all_ways(6)) == 13


def test_quiz_numbers():
    # think-before-you-tap: eight ways to stair five and five to stair four make thirteen for six
    assert climb_stairs(5) == 8 and climb_stairs(4) == 5 and climb_stairs(6) == 13
    # quiz: the loop runs n - 1 times, so zero times for one stair
    assert len(two_trace(1)) - 1 == 0


def test_cost_card_calls():
    assert plain_calls(6) == [5, 8, 5, 3, 2, 1, 1]
    assert sum(plain_calls(6)) == plain_calls_total(6) == 25
    assert plain_calls_total(45) == 3_672_623_805
    assert plain_calls_total(30) == 2_692_537


def test_two_variable_trace():
    # the two numbers after each step, for six stairs
    assert two_trace(6) == [(1, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 13)]
    # 44 additions for 45 stairs
    assert len(two_trace(45)) - 1 == 44


def test_watch_out_bug():
    # running the loop n times gives one step too many
    assert climb_off_by_one(1) == 2 != climb_stairs(1)
    assert climb_off_by_one(3) == 5 != climb_stairs(3)
    assert climb_off_by_one(6) == 21


# ---------- random cases against the brute force ----------
def test_random_against_brute():
    rng = random.Random(70)
    for _ in range(1200):
        n = rng.randint(1, 16)
        want = brute(n)
        for f in RUNGS:
            assert f(n) == want, (f.__name__, n)
        assert len(all_ways(n)) == want


def test_random_large_against_formula():
    rng = random.Random(7)
    for _ in range(1200):
        n = rng.randint(1, 45)
        want = by_formula(n)
        for f in FAST:
            assert f(n) == want, (f.__name__, n)


def test_every_n_to_forty_five_agree():
    for n in range(1, 46):
        assert climb_memo(n) == climb_table(n) == climb_stairs(n) == by_formula(n)
    for n in range(1, 25):
        assert climb_plain(n) == climb_stairs(n)


def test_counts_grow_by_the_last_move_rule():
    for n in range(2, 46):
        assert climb_stairs(n) == climb_stairs(n - 1) + climb_stairs(n - 2)

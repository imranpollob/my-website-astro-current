import itertools
import math
import random

import pytest

import solution as s
from solution import (gap_tries, gap_trace, leftover_tries, max_coins, max_coins_gaps, max_coins_leftovers,
                      max_coins_orders, max_coins_smallest_first, next_door_bug, order_calls, play, real_order,
                      smallest_first_order)

RUNGS = [max_coins_orders, max_coins_leftovers, max_coins_gaps, max_coins]
ROW = [1, 7, 3, 2]


def brute(nums):
    """Independent check: play out every order."""
    return max(sum(play(nums, o)) for o in itertools.permutations(range(len(nums))))


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([3, 1, 5, 8], 167), ([1, 5], 10)])
def test_official(nums, want):
    assert brute(nums) == want
    for f in RUNGS:
        assert f(nums) == want, f.__name__


def test_official_order():
    # 3*1*5 + 3*5*8 + 1*3*8 + 1*8*1
    assert play([3, 1, 5, 8], [1, 2, 0, 3]) == [15, 120, 24, 8]


# ---------- our example, and every number the cards say ----------
def test_main_example():
    assert brute(ROW) == 70
    for f in RUNGS:
        assert f(ROW) == 70


def test_problem_cards():
    assert 7 * 3 * 2 == 42 and play(ROW, [2, 3, 0, 1]) == [42, 14, 7, 7]
    assert play(ROW, [0, 1, 2, 3]) == [7, 21, 6, 2] and 7 + 21 + 6 + 2 == 36


def test_smallest_first_card():
    assert smallest_first_order(ROW) == [0, 3, 2, 1]  # no ties: the numbers are all different
    assert play(ROW, [0, 3, 2, 1]) == [7, 6, 21, 7]
    assert max_coins_smallest_first(ROW) == 41 < 70


def test_price_changes_card():
    assert play(ROW, [2, 1, 0, 3])[0] == 42          # the three first
    assert play(ROW, [1, 2, 0, 3])[1] == 1 * 3 * 2   # the three after the seven


def test_tangled_card():
    # with the seven gone, the one pays three while the three hangs there, and two once it is gone
    assert play(ROW, [1, 0, 2, 3])[1] == 3
    assert play(ROW, [1, 2, 0, 3])[2] == 2


def test_quiz_last_five():
    for order in itertools.permutations([0, 1, 3]):
        assert play([4, 9, 5, 2], [*order, 2])[-1] == 5


def test_first_pop_card():
    # pop one balloon first, then the best of the row that is left
    firsts = {ROW[i]: (s.pop_pay(ROW, i), brute(ROW[:i] + ROW[i + 1:])) for i in range(4)}
    assert firsts == {1: (7, 63), 7: (21, 12), 3: (42, 28), 2: (6, 35)}
    assert max(a + b for a, b in firsts.values()) == 70


def test_counts():
    assert [math.factorial(k) for k in (4, 10, 20)] == [24, 3_628_800, 2_432_902_008_176_640_000]
    seen = [0]

    def plain(nums):
        seen[0] += 1
        for i in range(len(nums)):
            plain(nums[:i] + nums[i + 1:])

    plain(ROW)
    assert seen[0] == order_calls(4) == 65
    rows = {tuple(c) for k in range(5) for c in itertools.combinations(ROW, k)}
    assert len(rows) == 16
    assert 2 ** 20 == 1_048_576 and len(str(2 ** 300)) == 91
    for n in range(1, 9):
        assert leftover_tries(n) == sum(k * math.comb(n, k) for k in range(n + 1))
        assert gap_tries(n) == sum(len(o) for _, o, _, _ in gap_trace(list(range(1, n + 1)))[1])
    assert leftover_tries(20) == 10_485_760
    assert gap_tries(4) == 20 and gap_tries(20) == 1540 and gap_tries(300) == 4_545_100


def test_walk_trace():
    dp, steps = gap_trace(ROW)
    assert [(g, b, ks) for g, _, b, ks in steps] == [
        ((0, 2), 7, [1]), ((1, 3), 21, [2]), ((2, 4), 42, [3]), ((3, 5), 6, [4]),
        ((0, 3), 28, [2]), ((1, 4), 56, [2]), ((2, 5), 56, [4]),
        ((0, 4), 63, [2]), ((1, 5), 63, [2]), ((0, 5), 70, [2])]
    opts = {g: o for g, o, _, _ in steps}
    assert opts[0, 3] == {1: (0, 3, 21, 24), 2: (7, 21, 0, 28)}
    assert opts[0, 5] == {1: (0, 1, 63, 64), 2: (7, 7, 56, 70), 3: (28, 3, 6, 37), 4: (63, 2, 0, 65)}


def test_real_order_card():
    assert real_order(ROW) == [0, 2, 3, 1]
    assert sum(play(ROW, real_order(ROW))) == 70
    assert play(ROW, [0, 2, 3, 1]) == [7, 42, 14, 7]


def test_next_door_bug():
    assert next_door_bug(ROW) == 76 == 7 + 21 + 42 + 6
    assert brute(ROW) < 76


def test_sides_are_independent():
    # keep the seven to the end: however the two sides are mixed, each side pays the same
    for order in itertools.permutations([0, 2, 3]):
        pays = dict(zip([*order, 1], play(ROW, [*order, 1])))
        assert pays[0] == 7 and pays[1] == 7
        assert pays[2] + pays[3] == (56 if order.index(2) < order.index(3) else 27)


# ---------- edge cases ----------
def test_edges():
    for f in RUNGS:
        assert f([5]) == 5
        assert f([0]) == 0
        assert f([0, 0, 0]) == 0
        assert f([4, 0, 6]) == brute([4, 0, 6]) == 30  # zero first, and four and six meet
        assert f([1, 1, 1, 1]) == 4


def big_row():
    rng = random.Random(1)
    return [rng.randint(0, 100) for _ in range(300)]


def test_limit_all_hundreds():
    # every pop between two hundreds pays a million, and the last two pay 10,000 and 100
    assert max_coins([100] * 300) == 298 * 10 ** 6 + 10 ** 4 + 100


def test_limit_random_top_down():
    # the top down version is not too deep at the default limit
    assert max_coins(big_row()) == max_coins_gaps(big_row())


def test_limit_random_real_order():
    big = big_row()
    assert sum(play(big, real_order(big))) == max_coins(big)


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(312)
    wrong = 0
    for _ in range(1500):
        nums = [rng.randint(0, 9) for _ in range(rng.randint(1, 6))]
        want = brute(nums)
        for f in RUNGS:
            assert f(nums) == want, (f.__name__, nums)
        assert sum(play(nums, real_order(nums))) == want
        wrong += max_coins_smallest_first(nums) != want
    assert wrong > 300


def test_random_larger():
    rng = random.Random(7)
    for _ in range(150):
        nums = [rng.randint(0, 100) for _ in range(rng.randint(7, 11))]
        assert max_coins(nums) == max_coins_leftovers(nums) == max_coins_gaps(nums)

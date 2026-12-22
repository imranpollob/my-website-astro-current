import itertools
import random

import pytest

from solution import (FREE, HOLD, SOLD, ask_counts, best_from, best_plan, buy_dips_sell_peaks, max_profit,
                      max_profit_one_at_a_time, max_profit_plain, max_profit_table, plain_calls_total,
                      plan_tree, table_trace)

RUNGS = [max_profit_plain, max_profit_table, max_profit]
STORY = [1, 5, 7, 2, 8]
NONE = float("-inf")


def brute(prices, cooldown=True):
    """Straight from the statement: every sequence of buy, sell and rest, keeping only the legal ones."""
    best = 0
    for acts in itertools.product("BSR", repeat=len(prices)):
        money, owns, sold_yesterday, legal = 0, False, False, True
        for price, act in zip(prices, acts):
            if act == "B":
                if owns or (cooldown and sold_yesterday):
                    legal = False
                    break
                money, owns = money - price, True
            elif act == "S":
                if not owns:
                    legal = False
                    break
                money, owns = money + price, False
            sold_yesterday = act == "S"
        if legal:
            best = max(best, money)
    return best


@pytest.mark.parametrize("fn", RUNGS)
@pytest.mark.parametrize("prices,want", [
    ([1, 2, 3, 0, 2], 3),       # official example 1
    ([1], 0),                   # official example 2
    (STORY, 10),
    ([9, 7, 4, 1], 0),          # only falling prices: never trade
    ([5, 5, 5], 0),
    ([0, 0, 0], 0),
    ([0, 1000], 1000),
    ([1, 2, 3, 4, 5], 4),
    ([1, 2, 1, 2], 1),          # the rest day blocks the second trade
])
def test_fixed(fn, prices, want):
    assert fn(prices) == want == brute(prices)


@pytest.mark.parametrize("fn", RUNGS)
def test_random_against_brute_force(fn):
    rng = random.Random(309)
    for _ in range(1500):
        prices = [rng.randint(0, rng.choice([3, 10, 1000])) for _ in range(rng.randint(1, 8))]
        assert fn(prices) == brute(prices), prices


def test_longest_input():
    rng = random.Random(1)
    prices = [rng.randint(0, 1000) for _ in range(5000)]
    assert max_profit(prices) == max_profit_table(prices) > 0
    saw = [0, 1000] * 2500
    # trades need a buy, a sale and a rest: one trade every four days of this saw
    assert max_profit(saw) == max_profit_table(saw) == 1000 * 1250


def test_walk_trace():
    assert table_trace(STORY) == [(NONE, NONE, 0), (-1, NONE, 0), (-1, 4, 0), (-1, 6, 4), (2, 1, 6), (2, 10, 6)]


def test_best_plan():
    assert best_plan(STORY) == [FREE, HOLD, SOLD, FREE, HOLD, SOLD]


def test_simple_rule_and_slip():
    assert buy_dips_sell_peaks(STORY) == (6, [(0, 2)])
    assert max_profit_one_at_a_time(STORY) == 12 == brute(STORY, cooldown=False)


def test_simple_rule_never_beats_the_best():
    rng = random.Random(7)
    for _ in range(1000):
        prices = [rng.randint(0, 9) for _ in range(rng.randint(1, 8))]
        assert buy_dips_sell_peaks(prices)[0] <= max_profit(prices), prices


def test_slip_is_the_problem_without_the_rest_day():
    rng = random.Random(8)
    for _ in range(1000):
        prices = [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
        assert max_profit_one_at_a_time(prices) == brute(prices, cooldown=False), prices


def count_calls(prices):
    import solution
    seen = []
    real = solution.best_from

    def spy(p, day, state):
        seen.append((day, state))
        return real(p, day, state)

    solution.best_from = spy
    try:
        solution.max_profit_plain(prices)
    finally:
        solution.best_from = real
    return seen


def test_call_counts():
    seen = count_calls(STORY)
    counts = ask_counts(5)
    for day in range(6):
        for state in (FREE, HOLD, SOLD):
            assert seen.count((day, state)) == counts[day][state]
    assert len(seen) == plain_calls_total(5) == 47
    assert plain_calls_total(30) == 62_608_679
    assert len(count_calls([1] * 12)) == plain_calls_total(12)
    assert len(str(plain_calls_total(5000))) == 1222
    assert counts[3] == {FREE: 2, HOLD: 3, SOLD: 2}


def test_plan_tree():
    levels = plan_tree(STORY, 3)
    assert [len(x) for x in levels] == [1, 2, 4, 7]
    assert [(s, m) for s, m, _, _ in levels[3]] == [
        (FREE, 0), (HOLD, -7), (HOLD, -5), (SOLD, 2), (HOLD, -1), (SOLD, 6), (FREE, 4)]
    assert best_from(STORY, 3, HOLD) == 8

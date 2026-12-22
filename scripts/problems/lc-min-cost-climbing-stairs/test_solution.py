import random

import pytest

from solution import (all_routes, best_route, greedy_route, min_cost, min_cost_plain,
                      min_cost_stop_short, min_cost_table, plain_calls, plain_calls_total,
                      route_count, table_trace, two_trace)

RUNGS = [min_cost_plain, min_cost_table, min_cost]
EX = [4, 7, 9, 1, 3, 2]


def brute(cost):
    return min(sum(cost[i] for i in route) for route in all_routes(len(cost)))


@pytest.mark.parametrize("rung", RUNGS)
def test_official_examples(rung):
    assert rung([10, 15, 20]) == 15
    assert rung([1, 100, 1, 1, 1, 100, 1, 1, 100, 1]) == 6


@pytest.mark.parametrize("rung", RUNGS)
def test_our_examples_and_edges(rung):
    assert rung(EX) == 10
    assert rung([5, 3]) == 3           # quiz: two stairs
    assert rung([3, 5]) == 3
    assert rung([0, 0]) == 0
    assert rung([0] * 10) == 0
    assert rung([999, 999]) == 999


@pytest.mark.parametrize("rung", [min_cost_table, min_cost])
def test_largest_input(rung):
    assert rung([999] * 1000) == 500 * 999
    assert rung([0] * 1000) == 0


@pytest.mark.parametrize("rung", RUNGS)
def test_input_not_changed(rung):
    cost = list(EX)
    rung(cost)
    assert cost == EX


def test_random_against_brute_force():
    rng = random.Random(746)
    for _ in range(3000):
        n = rng.randint(2, 12)
        hi = rng.choice([1, 3, 9, 999])
        cost = [rng.randint(0, hi) for _ in range(n)]
        want = brute(cost)
        for rung in RUNGS:
            assert rung(cost) == want, (rung.__name__, cost)
        route = best_route(cost)
        assert route[0] in (0, 1) and route[-1] == n
        assert all(b - a in (1, 2) for a, b in zip(route, route[1:]))
        assert sum(cost[i] for i in route[:-1]) == want
        assert greedy_route(cost)[0] >= want


def test_walk_trace():
    best, tries = table_trace(EX)
    assert best == [0, 0, 4, 7, 8, 8, 10]
    assert tries == {2: (7, 4), 3: (13, 7), 4: (8, 13), 5: (11, 8), 6: (10, 11)}
    assert all(a != b for a, b in tries.values())        # no ties, so the walk is unambiguous
    assert best_route(EX) == [1, 3, 5, 6]
    assert two_trace(EX) == [(0, 0), (0, 4), (4, 7), (7, 8), (8, 8), (8, 10)]


def test_card_two_route():
    assert [0, 2, 4] in all_routes(6)
    assert (EX[0], EX[0] + EX[2], EX[0] + EX[2] + EX[4]) == (4, 13, 16)


def test_cheaper_step_trap():
    assert greedy_route(EX) == (14, [0, 1, 3, 5, 6])


def test_stop_short_bug():
    assert min_cost_stop_short(EX) == 8
    assert min_cost(EX) == 10


def test_route_count():
    for n in range(2, 15):
        assert route_count(n) == len(all_routes(n))
    assert len(str(route_count(1000))) == 210


def test_call_counts():
    assert plain_calls(6) == [5, 8, 5, 3, 2, 1, 1]
    assert sum(plain_calls(6)) == plain_calls_total(6) == 25
    assert plain_calls_total(50) == 40_730_022_147


def test_mid_quiz():
    assert min(12 + 1, 10 + 4) == 13

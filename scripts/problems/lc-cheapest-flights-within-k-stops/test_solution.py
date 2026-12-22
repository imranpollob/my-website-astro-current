"""Run: python3 -m pytest -q -p no:cacheprovider scripts/problems/lc-cheapest-flights-within-k-stops"""
import random
from itertools import permutations
from math import inf

from solution import (DST, FLIGHTS, K, N, SRC, cheapest_first_once, cheapest, in_place,
                      round_trace, route_walk, trap_trace, try_every_route)

RIGHT = [cheapest, try_every_route]


def simple_paths(n, flights, src, dst, k):
    """Independent oracle: prices are positive, so the best trip never repeats a city."""
    price = {(a, b): p for a, b, p in flights}
    others = [c for c in range(n) if c not in (src, dst)]
    best = inf
    for stops in range(0, min(k, len(others)) + 1):
        for mid in permutations(others, stops):
            route = [src, *mid, dst]
            legs = list(zip(route, route[1:]))
            if all(leg in price for leg in legs):
                best = min(best, sum(price[leg] for leg in legs))
    return -1 if best == inf else best


def check(n, flights, src, dst, k, want):
    for f in RIGHT:
        assert f(n, flights, src, dst, k) == want, (f.__name__, n, flights, src, dst, k)
    assert simple_paths(n, flights, src, dst, k) == want


def test_official_examples():
    check(4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1, 700)
    check(3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1, 200)
    check(3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0, 500)


def test_card_example_for_every_limit():
    for k, want in [(0, -1), (1, 60), (2, 50), (3, 40), (4, 40)]:
        check(N, FLIGHTS, SRC, DST, k, want)
    assert (SRC, DST, K) == (0, 4, 2)


def test_edges():
    check(2, [], 0, 1, 1, -1)                      # no flights at all
    check(2, [(1, 0, 5)], 0, 1, 1, -1)             # only the wrong way
    check(2, [(0, 1, 7)], 0, 1, 0, 7)              # no stops, direct flight
    check(3, [(0, 1, 1), (1, 2, 1)], 0, 2, 0, -1)  # reachable, but not within the limit
    check(3, [(0, 1, 1), (1, 0, 1), (1, 2, 5)], 0, 2, 2, 6)  # a circle never helps


def test_round_walk_on_the_cards():
    rows, steps = round_trace(N, FLIGHTS, SRC, K)
    assert rows == [
        [0, inf, inf, inf, inf],
        [0, 10, inf, 50, inf],
        [0, 10, 20, 40, 60],
        [0, 10, 20, 30, 50],
    ]
    assert steps == [
        [(0, 1, 10), (0, 3, 50)],
        [(1, 2, 20), (3, 4, 60), (1, 3, 40)],
        [(2, 3, 30), (3, 4, 50)],
    ]


def test_try_every_route_walk_on_the_cards():
    assert route_walk(N, FLIGHTS, SRC, DST, K) == [
        (0, 1, 10, 1), (1, 2, 20, 2), (2, 3, 30, 3),
        (1, 3, 40, 2), (3, 4, 50, 3),
        (0, 3, 50, 1), (3, 4, 60, 2),
    ]


def test_shortcut_walk_on_the_cards_is_wrong():
    assert trap_trace(N, FLIGHTS, SRC, DST, K) == [
        ("use", 0, 0, 0), ("use", 10, 1, 1), ("use", 20, 2, 2), ("use", 30, 3, 3),
        ("skip", 40, 3, 2), ("skip", 50, 3, 1),
    ]
    assert cheapest_first_once(N, FLIGHTS, SRC, DST, K) == -1
    assert cheapest(N, FLIGHTS, SRC, DST, K) == 50


def test_in_place_bug_on_the_cards():
    assert in_place(N, FLIGHTS, SRC, DST, 0) == 40   # one round chains four flights
    assert in_place(N, FLIGHTS, SRC, DST, K) == 40
    assert cheapest(N, FLIGHTS, SRC, DST, K) == 50


def test_every_later_city_network_has_power_of_two_trips():
    for n in (5, 8, 10, 12):
        flights = [(a, b, 1) for a in range(n) for b in range(a + 1, n)]
        assert len(flights) == n * (n - 1) // 2
        walk = route_walk(n, flights, 0, n - 1, n - 2)
        assert sum(1 for _, b, _, _ in walk if b == n - 1) == 2 ** (n - 2)


def test_random_against_brute_force():
    rng = random.Random(787)
    for _ in range(4000):
        n = rng.randint(2, 6)
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        chosen = rng.sample(pairs, rng.randint(0, min(len(pairs), 12)))
        flights = [(a, b, rng.randint(1, 20)) for a, b in chosen]
        src, dst = rng.sample(range(n), 2)
        k = rng.randint(0, n - 1)
        check(n, flights, src, dst, k, simple_paths(n, flights, src, dst, k))
        assert round_trace(n, flights, src, k)[0][-1][dst] == (cheapest(n, flights, src, dst, k) if cheapest(n, flights, src, dst, k) != -1 else inf)

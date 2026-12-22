import random

import pytest

from solution import (daily_temperatures, daily_temperatures_jumps, daily_temperatures_scan, jump_visits,
                      scan_visits, stack_events)

RUNGS = [daily_temperatures_scan, daily_temperatures, daily_temperatures_jumps]

# the example every figure walks
TEMPS = [66, 61, 61, 58, 63, 62, 65]
WAIT = [0, 3, 2, 1, 2, 1, 0]


def check_all(temps, want):
    for f in RUNGS:
        assert f(list(temps)) == want, f.__name__


# ---------- official examples ----------
@pytest.mark.parametrize("temps, want", [
    ([73, 74, 75, 71, 69, 72, 76, 73], [1, 1, 4, 2, 1, 1, 0, 0]),
    ([30, 40, 50, 60], [1, 1, 1, 0]),
    ([30, 60, 90], [1, 1, 0]),
])
def test_official(temps, want):
    check_all(temps, want)


# ---------- our example and the edge cases ----------
def test_main_example():
    check_all(TEMPS, WAIT)


@pytest.mark.parametrize("temps, want", [
    ([50], [0]),                                  # a single day
    ([61, 61], [0, 0]),                           # equal is not warmer
    ([70, 70, 70, 70], [0, 0, 0, 0]),             # all equal
    ([90, 80, 70, 60], [0, 0, 0, 0]),             # never warmer
    ([30, 31, 32], [1, 1, 0]),                    # rising
    ([61, 61, 63], [2, 1, 0]),                    # two equal days, one warm day answers both
    ([100, 30, 100], [0, 1, 0]),                  # the limits of the range
])
def test_edges(temps, want):
    check_all(temps, want)


def test_less_or_equal_would_be_wrong():
    # the watch out card: popping on equal gives day 1 the answer 1
    wait, stack = [0] * 3, []
    temps = [61, 61, 63]
    for today, t in enumerate(temps):
        while stack and temps[stack[-1]] <= t:
            day = stack.pop()
            wait[day] = today - day
        stack.append(today)
    assert wait == [1, 1, 0]
    assert daily_temperatures(temps) == [2, 1, 0]


# ---------- the traces the walks show ----------
def test_scan_trace():
    visits = scan_visits(TEMPS)
    assert visits == [[1, 2, 3, 4, 5, 6], [2, 3, 4], [3, 4], [4], [5, 6], [6], []]
    assert sum(map(len, visits)) == 15


def test_stack_trace():
    assert stack_events(TEMPS) == [
        ("push", 0), ("push", 1), ("push", 2), ("push", 3),
        ("pop", 3, 4), ("pop", 2, 4), ("pop", 1, 4), ("push", 4),
        ("push", 5),
        ("pop", 5, 6), ("pop", 4, 6), ("push", 6),
    ]


def test_jump_trace():
    assert jump_visits(TEMPS) == [[1, 4, 6], [2, 4], [3, 4], [4], [5, 6], [6], []]


# ---------- the numbers on the cost cards ----------
def test_cost_numbers():
    n = 100_000
    assert n * (n - 1) // 2 == 4_999_950_000          # plain scan when no day is ever warmer
    small = [70] * 2000
    assert sum(map(len, scan_visits(small))) == 2000 * 1999 // 2
    assert stack_events(small) == [("push", i) for i in range(2000)]
    assert sum(map(len, jump_visits(small))) == 1999


# ---------- random ----------
def random_temps(rng):
    n = rng.randint(1, 40)
    lo, hi = rng.choice([(30, 33), (30, 100), (60, 62)])
    temps = [rng.randint(lo, hi) for _ in range(n)]
    shape = rng.random()
    if shape < 0.15:
        temps.sort()
    elif shape < 0.3:
        temps.sort(reverse=True)
    return temps


def test_random_against_brute_force():
    rng = random.Random(739)
    for _ in range(5000):
        temps = random_temps(rng)
        want = [next((j - i for j in range(i + 1, len(temps)) if temps[j] > temps[i]), 0)
                for i in range(len(temps))]
        check_all(temps, want)
        events = stack_events(temps)
        assert len(events) <= 2 * len(temps)
        # the jumping version: every check ends a day's search or skips a day for good
        visits = jump_visits(temps)
        assert sum(map(len, visits)) <= 2 * len(temps)
        jumped_from = [j for seen in visits for j in seen[:-1]]
        assert len(jumped_from) == len(set(jumped_from))
        # a day that was jumped from is never looked at again by an earlier day
        for i, seen in enumerate(visits):
            for j in seen[:-1]:
                assert all(j not in visits[earlier] for earlier in range(i))


def test_large_inputs():
    rng = random.Random(1)
    for temps in ([100] * 100_000, [rng.randint(30, 100) for _ in range(100_000)]):
        assert daily_temperatures(temps) == daily_temperatures_jumps(temps)
        assert sum(map(len, jump_visits(temps))) <= 200_000

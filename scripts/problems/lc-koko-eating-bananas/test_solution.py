import random

from solution import (
    hours_needed,
    hours_rounded_down,
    min_speed,
    min_speed_drops_mid,
    min_speed_try_each,
    trace_search,
    trace_try_each,
)

PILES, H = [9, 5, 12, 8], 6  # the example every figure uses
RUNGS = [min_speed_try_each, min_speed]


def simulate(piles, speed):
    """Count hours by living them: one pile per hour, the rest of the hour is wasted."""
    left, hours = list(piles), 0
    while any(left):
        i = next(j for j, p in enumerate(left) if p)
        left[i] -= min(speed, left[i])
        hours += 1
    return hours


def oracle(piles, h):
    return next(k for k in range(1, max(piles) + 1) if simulate(piles, k) <= h)


def test_official_examples():
    for fn in RUNGS:
        assert fn([3, 6, 7, 11], 8) == 4
        assert fn([30, 11, 23, 4, 20], 5) == 30
        assert fn([30, 11, 23, 4, 20], 6) == 23


def test_our_example_and_edges():
    for fn in RUNGS:
        assert fn(PILES, H) == 8
        assert fn(PILES, 5) == 9
        assert fn(PILES, len(PILES)) == max(PILES) == 12  # one hour per pile
        assert fn(PILES, sum(PILES)) == 1                 # time to spare
        assert fn([1], 1) == 1
        assert fn([1], 10**9) == 1
        assert fn([7], 2) == 4
    assert min_speed([10**9], 1) == 10**9
    assert min_speed([10**9], 2) == 5 * 10**8
    assert min_speed([10**9] * 10**4, 10**4) == 10**9


def test_hours():
    assert [hours_needed([p], 8) for p in PILES] == [2, 1, 2, 1]
    assert [hours_needed([p], 4) for p in PILES] == [3, 2, 3, 2]
    assert hours_needed(PILES, 4) == 10
    assert hours_needed(PILES, 8) == 6
    assert hours_needed(PILES, 12) == 4


def test_try_each_trace():
    assert trace_try_each(PILES, H) == [(1, 34), (2, 18), (3, 12), (4, 10), (5, 8), (6, 7), (7, 7), (8, 6)]


def test_search_trace():
    assert trace_search(PILES, H) == ([(1, 6, 12, 7), (7, 9, 12, 5), (7, 8, 9, 6), (7, 7, 8, 7)], 8)


def test_the_two_slips_are_real():
    # dropping the middle passes our first example by luck, then fails with five hours
    assert min_speed_drops_mid(PILES, 6) == 8
    assert min_speed_drops_mid(PILES, 5) == 8 != min_speed(PILES, 5)
    assert hours_needed(PILES, 8) == 6 > 5
    # rounding down says speed 5 is fine when it needs eight hours
    assert hours_rounded_down(PILES, 5) == 5 <= H
    assert hours_needed(PILES, 5) == 8 > H


def test_try_count_for_the_cost_card():
    # a billion speeds: at most thirty tries, whichever way the answers go
    counts = [len(trace_search([10**9], h)[0]) for h in (1, 2, 3, 10**3, 10**6, 10**9)]
    assert max(counts) == 30
    assert (10**9 - 1).bit_length() == 30


def test_random():
    rng = random.Random(875)
    for _ in range(3000):
        piles = [rng.randint(1, rng.choice([3, 12, 60])) for _ in range(rng.randint(1, 8))]
        h = rng.randint(len(piles), sum(piles) + 3)
        want = oracle(piles, h)
        for fn in RUNGS:
            assert fn(piles, h) == want, (fn.__name__, piles, h)
        speed = rng.randint(1, max(piles) + 2)
        assert hours_needed(piles, speed) == simulate(piles, speed)
        assert hours_needed(piles, speed + 1) <= hours_needed(piles, speed)

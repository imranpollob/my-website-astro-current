import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (lists_counted, look_count, per_bar, steps, trap, trap_by_flow, trap_by_layers,  # noqa: E402
                      trap_lists, trap_look, trap_measure_first_bug)

RUNGS = [trap_look, trap_lists, trap]
ORACLES = [trap_by_layers, trap_by_flow]
BARS = [2, 0, 4, 1, 3, 6, 0, 5, 1, 3]


class Counting(list):
    """A list that counts how many items are read, by index, slice or loop."""
    reads = 0

    def __getitem__(self, k):
        got = super().__getitem__(k)
        Counting.reads += len(got) if isinstance(k, slice) else 1
        return got


@pytest.mark.parametrize("f", RUNGS + ORACLES)
@pytest.mark.parametrize("bars,want", [([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1], 6), ([4, 2, 0, 3, 2, 5], 9)])
def test_official(f, bars, want):
    assert f(bars) == want


@pytest.mark.parametrize("f", RUNGS + ORACLES)
@pytest.mark.parametrize("bars,want", [
    (BARS, 13),
    ([7], 0), ([0], 0), ([5, 2], 0), ([2, 5], 0),   # one or two bars hold nothing
    ([0, 0, 0], 0),
    ([4, 3, 1], 0), ([1, 3, 4], 0),                 # only falling, only rising
    ([4, 3, 1, 3], 2),                              # the "wall on both sides" card
    ([5, 0, 2, 0, 4], 10),                          # the "low bar" card
    ([5, 5, 5], 0), ([5, 1, 5], 4), ([5, 1, 1, 5], 8),   # plateau, equal walls
    ([3, 0, 0, 3, 0, 3], 9),
])
def test_cases(f, bars, want):
    assert f(bars) == want


def test_main_example():
    assert [w for *_, w in per_bar(BARS)] == [0, 2, 0, 3, 1, 0, 5, 0, 2, 0]
    assert [p[0] for p in per_bar(BARS)] == [2, 2, 4, 4, 4, 6, 6, 6, 6, 6]
    assert [p[1] for p in per_bar(BARS)] == [6, 6, 6, 6, 6, 6, 5, 5, 3, 3]
    assert [p[2] for p in per_bar(BARS)] == [2, 2, 4, 4, 4, 6, 5, 5, 3, 3]


def test_small_cards():
    assert per_bar(BARS)[3] == (4, 6, 4, 3)                 # the bar we stand on
    assert [w for *_, w in per_bar([5, 0, 2, 0, 4])] == [0, 4, 2, 4, 0]
    assert min(7, 4) - 1 == 3                                # the mid-deck quiz
    assert per_bar([7, 1, 4])[1] == (7, 4, 4, 3)
    assert trap([2, 4, 6]) == 0                              # the last quiz


def test_walk_trace():
    assert steps(BARS) == [
        ("left", 1, 9, 2, 3, 2, 2),
        ("left", 2, 9, 4, 3, 0, 2),
        ("right", 2, 8, 4, 3, 2, 4),
        ("right", 2, 7, 4, 5, 0, 4),
        ("left", 3, 7, 4, 5, 3, 7),
        ("left", 4, 7, 4, 5, 1, 8),
        ("left", 5, 7, 6, 5, 0, 8),
        ("right", 5, 6, 6, 5, 5, 13),
        ("right", 5, 5, 6, 6, 0, 13),
    ]


def test_hidden_middle():
    """Why it works: with walls 2 and 3, the bar after the 2 holds 2 whatever is hidden between."""
    rng = random.Random(1)
    for mid in ([4, 1, 3, 6, 0, 5, 1], [0] * 7, [1, 0, 1, 1, 0, 1, 0], [9, 0, 9, 2, 9, 1, 9]):
        assert per_bar([2, 0, *mid, 3])[1][2] == 2
    for _ in range(2000):
        assert per_bar([2, 0, *[rng.randint(0, 9) for _ in range(7)], 3])[1][2] == 2


def test_cost_numbers():
    # counted while the real code runs
    for n in (10, 57):
        Counting.reads = 0
        trap_look(Counting([1] * n))
        assert Counting.reads == look_count(n) == n * (n + 1)
    assert look_count(10) == 110
    assert look_count(20_000) == 400_020_000                 # about four hundred million
    assert lists_counted(BARS) == (13, 30, 20)
    rng = random.Random(3)
    big = [rng.randint(0, 100_000) for _ in range(20_000)]
    assert lists_counted(big) == (trap_lists(big), 60_000, 40_000)
    assert len(steps(big)) == 19_999
    assert len(steps(BARS)) == 9


def test_bug():
    assert trap_measure_first_bug(BARS) == [2, -2, 2, -2, 3, 1, -2, 5, -1]
    assert sum(trap_measure_first_bug(BARS)) == 6


def test_pointers_meet_on_a_tallest_bar():
    rng = random.Random(7)
    for _ in range(2000):
        bars = [rng.randint(0, 6) for _ in range(rng.randint(2, 12))]
        _, l, r, *_ = steps(bars)[-1]
        assert l == r and bars[l] == max(bars)


def test_ties_can_move_either_side():
    def trap_tie_left(bars):
        left, right = 0, len(bars) - 1
        lwall, rwall, water = bars[left], bars[right], 0
        while left < right:
            if lwall <= rwall:
                left += 1
                lwall = max(lwall, bars[left])
                water += lwall - bars[left]
            else:
                right -= 1
                rwall = max(rwall, bars[right])
                water += rwall - bars[right]
        return water
    rng = random.Random(8)
    for _ in range(3000):
        bars = [rng.randint(0, 4) for _ in range(rng.randint(1, 12))]
        assert trap_tie_left(bars) == trap(bars) == trap_by_layers(bars)


def test_random_against_brute_force():
    rng = random.Random(42)
    for _ in range(5000):
        bars = [rng.randint(0, rng.choice([2, 6, 30])) for _ in range(rng.randint(1, 14))]
        want = trap_by_layers(bars)
        assert trap_by_flow(bars) == want, bars
        assert [f(bars) for f in RUNGS] == [want] * 3, bars
        assert lists_counted(bars) == (want, 3 * len(bars), 2 * len(bars))
        assert (steps(bars) or [(0,)])[-1][-1] == want


def test_large_inputs():
    n = 20_000
    rng = random.Random(9)
    bars = [rng.randint(0, 100_000) for _ in range(n)]
    assert trap(bars) == trap_lists(bars)
    assert trap([100_000] + [0] * (n - 2) + [100_000]) == 100_000 * (n - 2)

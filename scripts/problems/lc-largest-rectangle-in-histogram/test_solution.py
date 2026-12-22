import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (events, largest_every_range, largest_rectangle, largest_stretch, largest_width_bug,  # noqa: E402
                      stretch_all, stretch_steps)

RUNGS = [largest_stretch, largest_rectangle]
BARS = [3, 1, 4, 5, 3, 6, 2]


@pytest.mark.parametrize("f", RUNGS)
@pytest.mark.parametrize("bars,want", [([2, 1, 5, 6, 2, 3], 10), ([2, 4], 4)])
def test_official(f, bars, want):
    assert f(bars) == want


@pytest.mark.parametrize("f", RUNGS + [largest_every_range])
@pytest.mark.parametrize("bars,want", [
    (BARS, 12),
    ([5], 5), ([0], 0), ([0, 0, 0], 0),
    ([2, 0, 2], 2), ([3, 3, 0, 4], 6),   # a zero bar splits the row
    ([1, 2, 3], 4), ([3, 2, 1], 4),      # only rising, only falling
    ([2, 4, 4, 1], 8), ([3, 3, 3], 9),   # equal bars
    ([1, 3, 5, 2], 6),                   # the key idea card
    ([10_000] * 5, 50_000),
])
def test_cases(f, bars, want):
    assert f(bars) == want


def test_main_example():
    assert stretch_all(BARS) == [(0, 0, 3), (0, 6, 7), (2, 3, 8), (3, 3, 5), (2, 5, 12), (5, 5, 6), (2, 6, 10)]
    # the tallest bar alone and the full width both lose, and the best is unique
    assert max(BARS) * 1 == 6 and min(BARS) * len(BARS) == 7
    ranges = [min(BARS[i:j]) * (j - i) for i in range(7) for j in range(i + 1, 8)]
    assert ranges.count(12) == 1 and max(ranges) == 12


def test_quiz_numbers():
    assert stretch_all([2, 6, 5, 7, 3])[2] == (1, 3, 15)
    stack = [2, 4, 7]
    assert [h for h in stack[::-1] if h >= 5] == [7]
    assert largest_rectangle([1, 2, 3]) == 4


def test_walk_trace():
    assert events(BARS) == [
        ("arrive", 0), ("push", 0, (0,)),
        ("arrive", 1), ("pop", 0, -1, 1, 1, 3, 3), ("push", 1, (1,)),
        ("arrive", 2), ("push", 2, (1, 2)),
        ("arrive", 3), ("push", 3, (1, 2, 3)),
        ("arrive", 4), ("pop", 3, 2, 4, 1, 5, 5), ("pop", 2, 1, 4, 2, 8, 8), ("push", 4, (1, 4)),
        ("arrive", 5), ("push", 5, (1, 4, 5)),
        ("arrive", 6), ("pop", 5, 4, 6, 1, 6, 8), ("pop", 4, 1, 6, 4, 12, 12), ("push", 6, (1, 6)),
        ("arrive", 7), ("pop", 6, 1, 7, 5, 10, 12), ("pop", 1, -1, 7, 7, 7, 12),
    ]


def test_key_idea_trace():
    pops = [e for e in events([1, 3, 5, 2]) if e[0] == "pop"]
    assert pops[:2] == [("pop", 2, 1, 3, 1, 5, 5), ("pop", 1, 0, 3, 2, 6, 6)]


def test_equal_bars_trace():
    pops = [e for e in events([2, 4, 4, 1]) if e[0] == "pop"]
    assert pops[:3] == [("pop", 1, 0, 2, 1, 4, 4), ("pop", 2, 0, 3, 2, 8, 8), ("pop", 0, -1, 3, 3, 6, 8)]


def test_width_bug():
    assert largest_width_bug(BARS) == 8


def test_cost_numbers():
    assert stretch_steps([4] * 7) == 7 * 6
    assert stretch_steps([4] * 300) == 300 * 299
    n = 100_000
    assert n * (n - 1) == 9_999_900_000       # about ten billion
    for bars in ([4] * 500, list(range(500)), list(range(500, 0, -1)), BARS):
        ev = events(bars)
        assert sum(e[0] == "push" for e in ev) == len(bars)
        assert sum(e[0] == "pop" for e in ev) == len(bars)


def test_random_against_brute_force():
    rng = random.Random(84)
    for _ in range(3000):
        bars = [rng.randint(0, rng.choice([2, 6, 30])) for _ in range(rng.randint(1, 14))]
        want = largest_every_range(bars)
        assert [f(bars) for f in RUNGS] == [want] * len(RUNGS), bars
        assert max(a for *_, a in stretch_all(bars)) == want


def test_large_inputs():
    n = 100_000
    assert largest_rectangle([10_000] * n) == 10**9
    assert largest_rectangle(list(range(1, n + 1))) == 50_000 * 50_001

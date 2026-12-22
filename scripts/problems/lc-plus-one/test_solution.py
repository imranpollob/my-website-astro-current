import random

import pytest

from solution import carry_trace, plus_one, plus_one_carry, plus_one_number, trace

RUNGS = [plus_one_number, plus_one_carry, plus_one]

CASES = [
    # official LeetCode examples
    ([1, 2, 3], [1, 2, 4]),
    ([4, 3, 2, 1], [4, 3, 2, 2]),
    ([9, 9, 9, 9], [1, 0, 0, 0, 0]),
    ([9], [1, 0]),
    # the cards' examples
    ([2, 7, 4], [2, 7, 5]),
    ([3, 8, 9], [3, 9, 0]),
    ([9, 9], [1, 0, 0]),
    ([5, 2, 3], [5, 2, 4]),
    ([5, 2, 9], [5, 3, 0]),
    ([5, 9, 9], [6, 0, 0]),
    ([6, 0, 9, 9], [6, 1, 0, 0]),
    ([4, 1, 9, 9], [4, 2, 0, 0]),
    ([7, 2, 5, 9, 9], [7, 2, 6, 0, 0]),
    ([9, 9, 9], [1, 0, 0, 0]),
    # edges: a lone zero, the longest inputs
    ([0], [1]),
    ([1] + [0] * 99, [1] + [0] * 98 + [1]),
    ([9] * 100, [1] + [0] * 100),
]


@pytest.mark.parametrize("fn", RUNGS)
@pytest.mark.parametrize("digits,expected", CASES)
def test_fixed(fn, digits, expected):
    assert fn(list(digits)) == expected


def random_digits(rng):
    """Uniform digits almost never end in several nines, so bias towards them."""
    n = rng.randint(1, 100)
    nines = rng.choice([0, 0, 1, 2, rng.randint(0, n), n])
    head = [rng.randint(0, 9) for _ in range(n - nines)]
    if head:
        head[0] = rng.randint(1, 9)
    return head + [9] * nines


def test_random():
    rng = random.Random(66)
    for _ in range(5000):
        digits = random_digits(rng)
        want = plus_one_number(list(digits))
        assert plus_one_carry(list(digits)) == want
        assert plus_one(list(digits)) == want


def test_walk_trace():
    assert trace([4, 1, 9, 9]) == [(3, 9, 0, False), (2, 9, 0, False), (1, 1, 2, True)]
    assert trace([9, 9, 9]) == [(2, 9, 0, False), (1, 9, 0, False), (0, 9, 0, False)]


def test_paper_trace():
    assert carry_trace([4, 1, 9, 9]) == [(3, 9, 1, 0, 1), (2, 9, 1, 0, 1), (1, 1, 1, 2, 0), (0, 4, 0, 4, 0)]


def test_boxes_visited():
    """The counts on the cost cards, for 100 digits."""
    usual = [1] * 100
    worst = [9] * 100
    assert len(carry_trace(usual)) == len(carry_trace(worst)) == 100
    assert len(trace(usual)) == 1
    assert len(trace(worst)) == 100


def test_nine_of_ten_last_digits_stop_at_once():
    assert sum(len(trace([1, d])) == 1 for d in range(10)) == 9


def test_sixty_four_bits_hold_nineteen_digits():
    assert len(str(2**63 - 1)) == 19

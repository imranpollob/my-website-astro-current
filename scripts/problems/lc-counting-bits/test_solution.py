import random

import pytest

from solution import (count_bits, count_from_scratch, count_no_parens, peel_steps, peel_total, peel_trace,
                      table_trace)

RUNGS = [count_from_scratch, count_bits]


def brute(n):
    """Independent check: write each number in binary text and count the '1' characters."""
    return [format(i, "b").count("1") for i in range(n + 1)]


# ---------- official examples ----------
@pytest.mark.parametrize("n, want", [(2, [0, 1, 1]), (5, [0, 1, 1, 2, 1, 2])])
def test_official(n, want):
    for f in RUNGS:
        assert f(n) == want, f.__name__


# ---------- edge cases from The rules ----------
def test_zero():
    for f in RUNGS:
        assert f(0) == [0], f.__name__


def test_one():
    for f in RUNGS:
        assert f(1) == [0, 1], f.__name__


def test_length_is_n_plus_one():
    for f in RUNGS:
        for n in (0, 1, 2, 17, 100):
            assert len(f(n)) == n + 1


def test_largest_input():
    n = 100_000
    want = brute(n)
    assert count_bits(n) == want
    assert count_from_scratch(n) == want
    assert max(want) == 16 and n.bit_length() == 17  # 17 bits, at most sixteen ones (65535)
    assert want[65535] == 16


def test_powers_of_two_have_one_bit():
    got = count_bits(1 << 12)
    for k in range(13):
        assert got[1 << k] == 1


# ---------- the numbers on the cards ----------
def test_cover_and_problem_card_ten():
    want = [0, 1, 1, 2, 1, 2, 2, 3, 1, 2, 2]
    for f in RUNGS:
        assert f(10) == want
    assert [format(i, "b") for i in range(11)] == ["0", "1", "10", "11", "100", "101", "110", "111", "1000", "1001", "1010"]


def test_think_first_cut_the_last_bit():
    assert 9 >> 1 == 4 and format(9, "b") == "1001" and format(4, "b") == "100"
    assert 10 >> 1 == 5 and format(10, "b") == "1010" and format(5, "b") == "101"
    assert 11 >> 1 == 5 and format(11, "b") == "1011"


def test_obvious_way_peel_eleven():
    assert peel_trace(11) == [(11, 1, 1, 5), (5, 1, 2, 2), (2, 0, 2, 1), (1, 1, 3, 0)]
    assert peel_steps(11) == 4
    # the leftovers 5, 2, 1 are numbers the table already counted
    ans = count_bits(11)
    assert [ans[5], ans[2], ans[1]] == [2, 1, 1]


def test_obvious_way_steps_per_number():
    assert [peel_steps(i) for i in range(11)] == [0, 1, 2, 2, 3, 3, 3, 3, 4, 4, 4]
    assert peel_total(10) == 29


def test_obvious_way_cost_at_largest_input():
    assert peel_total(100_000) == 1_568_946


def test_walk_trace():
    rows = table_trace(10)
    assert rows == [
        (1, 0, 1, 0, 1),
        (2, 1, 0, 1, 1),
        (3, 1, 1, 1, 2),
        (4, 2, 0, 1, 1),
        (5, 2, 1, 1, 2),
        (6, 3, 0, 2, 2),
        (7, 3, 1, 2, 3),
        (8, 4, 0, 1, 1),
        (9, 4, 1, 1, 2),
        (10, 5, 0, 2, 2),
    ]
    # every number reads a smaller index
    assert all(half < i for i, half, *_ in rows)


def test_quiz_numbers():
    assert 11 >> 1 == 5
    assert count_bits(7)[7] == 3 and count_bits(8)[8] == 1


# ---------- the watch-out bug ----------
def test_no_parens_is_wrong():
    # ans[i >> 1] + i & 1 reads as (ans[i >> 1] + i) & 1, so it only ever gives 0 or 1
    assert count_no_parens(5) == [0, 1, 1, 0, 1, 0]
    assert count_no_parens(5) != count_bits(5)
    assert set(count_no_parens(200)) <= {0, 1}
    # the card's example: i = 5, ans[2] = 1, so (1 + 5) & 1 = 0, while 1 + (5 & 1) = 2
    assert count_bits(5)[2] == 1 and (1 + 5) & 1 == 0 and 1 + (5 & 1) == 2
    # the card shows i = 3: the table holds ans[1] = 1, so (1 + 3) & 1 = 0 where the answer is 2
    assert count_bits(3)[1] == 1 and (1 + 3) & 1 == 0 and 1 + (3 & 1) == 2
    assert count_no_parens(3)[3] == 0 and count_bits(3)[3] == 2


# ---------- random cases against the brute force ----------
def test_random_cases():
    rnd = random.Random(338)
    for _ in range(1500):
        n = rnd.choice([rnd.randint(0, 20), rnd.randint(0, 300), rnd.randint(0, 5000)])
        want = brute(n)
        for f in RUNGS:
            assert f(n) == want, (f.__name__, n)


def test_every_small_n():
    for n in range(0, 300):
        want = brute(n)
        for f in RUNGS:
            assert f(n) == want

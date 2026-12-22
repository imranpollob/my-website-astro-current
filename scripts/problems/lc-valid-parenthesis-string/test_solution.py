import itertools
import random

import pytest

from solution import (all_readings, bug_no_high_check, bug_no_lift, check_valid_string,
                      count_updates, counts_trace, is_balanced, live_readings, open_counts,
                      range_trace, valid_by_counts, valid_by_every_reading)

RUNGS = [valid_by_every_reading, valid_by_counts, check_valid_string]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("s,want", [("()", True), ("(*)", True), ("(*))", True), ("(", False)])
def test_official_examples(rung, s, want):
    assert rung(s) is want


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("s,want", [
    ("(*)*)", True), ("(*))(*", True), ("*))**", False), ("*((*", False),
    (")(", False), ("*(", False), ("(*", True), ("*", True), (")", False),
    ("*)", True), (")*", False), ("**(", False),
])
def test_our_examples(rung, s, want):
    assert rung(s) is want


def test_longest_inputs():
    assert check_valid_string("*" * 100) and valid_by_counts("*" * 100)
    for s in ("*" * 99 + "(", ")" + "*" * 99, "(" * 100):
        assert not check_valid_string(s) and not valid_by_counts(s)


def test_the_example_readings():
    got = all_readings("(*)*)")
    assert len(got) == 9
    assert [t for _, t, ok in got if ok] == ["(())", "()()"]
    assert sum(not ok for _, _, ok in got) == 7
    # card 2: drop the first star, open with the second
    assert (("", "("), "()()", True) in got


def test_counter_cards():
    assert open_counts("(()())") == [1, 2, 1, 2, 1, 0] and is_balanced("(()())")
    assert open_counts(")(") == [-1, 0] and not is_balanced(")(")
    # card "what must you remember": two readings of "(**" leave one open
    assert open_counts("(") == [1] and open_counts("()(")[-1] == 1


def test_repeats_after_four_characters():
    assert sorted(live_readings("(*)*")) == [0, 0, 1, 1, 2]


def test_counts_walk():
    assert counts_trace("(*)*)") == [[0], [1], [0, 1, 2], [0, 1], [0, 1, 2], [0, 1]]


def test_range_walks():
    assert range_trace("(*))(*") == [
        ("(", 1, 1, 1), ("*", 0, 2, 0), (")", -1, 1, 0), (")", -1, 0, 0), ("(", 1, 1, 1), ("*", 0, 2, 0)]
    assert range_trace("*))**") == [("*", -1, 1, 0), (")", -1, 0, 0), (")", -1, -1, None)]
    assert range_trace("*((*") == [("*", -1, 1, 0), ("(", 1, 2, 1), ("(", 2, 3, 2), ("*", 1, 4, 1)]


def test_bugs():
    assert check_valid_string("*)") is True and bug_no_lift("*)") is False
    assert check_valid_string(")*") is False and bug_no_high_check(")*") is True


def test_cost_numbers():
    assert 3 ** 2 == 9 and 3 ** 10 == 59_049
    assert len(str(3 ** 99)) == 48
    assert count_updates("*" * 100) == 15_150  # the most: every set grows
    assert count_updates("*" * 99 + "(") == 14_950


def test_the_set_is_always_a_run():
    """'Why it works': rung 2's set is exactly range(low, high + 1) at every step."""
    for n in range(1, 9):
        for chars in itertools.product("()*", repeat=n):
            s = "".join(chars)
            sets = counts_trace(s)
            assert all(len(st) <= k + 1 for k, st in enumerate(sets))  # card "fast enough"
            for i, (_, _, high, low) in enumerate(range_trace(s), 1):
                if low is None:
                    assert sets[i] == []
                else:
                    assert sets[i] == list(range(low, high + 1)), (s, i)


def test_random_against_brute():
    rng = random.Random(108)
    yes = 0
    for _ in range(4000):
        s = "".join(rng.choice("()*") for _ in range(rng.randint(1, 10)))
        want = valid_by_every_reading(s)
        yes += want
        assert valid_by_counts(s) is want, s
        assert check_valid_string(s) is want, s
    assert 500 < yes < 3500


def test_random_long_against_counts():
    rng = random.Random(678)
    for _ in range(2000):
        s = "".join(rng.choice("()*") for _ in range(rng.randint(1, 100)))
        assert check_valid_string(s) is valid_by_counts(s), s

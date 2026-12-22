import itertools
import math
import random
import string

import pytest

from solution import (KEYS, grow_rounds, letter_combinations, letter_combinations_grow,
                      letter_combinations_loops, letters_by_formula, trace)

RUNGS = [letter_combinations_loops, letter_combinations_grow, letter_combinations]
ALL_INPUTS = ["".join(p) for n in range(1, 5) for p in itertools.product("23456789", repeat=n)]


def oracle(digits):
    """An independent check: the Cartesian product of the letter groups."""
    groups = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
    return ["".join(p) for p in itertools.product(*(groups[d] for d in digits))]


def test_keypad_table():
    assert "".join(KEYS[d] for d in "23456789") == string.ascii_lowercase
    assert [len(KEYS[d]) for d in "23456789"] == [3, 3, 3, 3, 3, 4, 3, 4]


@pytest.mark.parametrize("solve", RUNGS)
def test_official_examples(solve):
    assert sorted(solve("23")) == ["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]
    assert sorted(solve("2")) == ["a", "b", "c"]


@pytest.mark.parametrize("solve", RUNGS)
def test_card_examples(solve):
    assert solve("57") == ["jp", "jq", "jr", "js", "kp", "kq", "kr", "ks", "lp", "lq", "lr", "ls"]
    assert solve("5") == ["j", "k", "l"]
    assert solve("9") == ["w", "x", "y", "z"]
    assert len(solve("7979")) == 256
    assert len(solve("234")) == 27


def test_every_possible_input():
    assert len(ALL_INPUTS) == 4680
    for digits in ALL_INPUTS:
        want = oracle(digits)
        assert len(want) == math.prod(len(KEYS[d]) for d in digits)
        assert len(set(want)) == len(want)
        for solve in RUNGS:
            assert solve(digits) == want, (solve.__name__, digits)


def test_random_inputs():
    rng = random.Random(17)
    for _ in range(2000):
        digits = "".join(rng.choice("23456789") for _ in range(rng.randint(1, 4)))
        brute = sorted(letter_combinations_loops(digits))
        assert sorted(letter_combinations_grow(digits)) == brute
        assert sorted(letter_combinations(digits)) == brute == sorted(oracle(digits))


@pytest.mark.parametrize("solve", RUNGS)
def test_empty_input(solve):
    assert solve("") == []


def test_walk_trace():
    """The exact steps the three walk cards draw."""
    events = trace("57")
    want = []
    for first in "jkl":
        want.append(("place", first))
        for second in "pqrs":
            want += [("place", first + second), ("found", first + second), ("undo", first)]
        want.append(("undo", ""))
    assert events == want
    assert [p for k, p in events if k == "found"] == letter_combinations("57")
    assert sum(k == "place" for k, _ in events) == 15


def test_grow_rounds():
    assert grow_rounds("57") == [[""], ["j", "k", "l"], letter_combinations("57")]
    rounds = grow_rounds("7979")
    assert [len(r) for r in rounds] == [1, 4, 16, 64, 256]
    assert rounds[-1] == letter_combinations_grow("7979")
    assert sum(len(r) for r in rounds[1:]) == 340          # strings the list way builds
    assert sum(len(w) for w in rounds[-2]) == 192          # letters it holds going into the last round


def test_formula_bug():
    assert all(letters_by_formula(d) == KEYS[d] for d in "23456")
    assert letters_by_formula("7") == "pqr"
    assert letters_by_formula("8") == "stu"
    assert letters_by_formula("9") == "vwx"

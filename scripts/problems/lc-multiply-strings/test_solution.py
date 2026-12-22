import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (add_strings, count_steps, multiply, multiply_rows,  # noqa: E402
                      times_digit, trace_add, trace_carry,  # noqa: E402
                      trace_drop, trace_rows)

RUNGS = [multiply_rows, multiply]


def oracle(a, b):
    """Only the tests may use Python's big integers."""
    return str(int(a) * int(b))


def check(a, b):
    for f in RUNGS:
        assert f(a, b) == oracle(a, b), (f.__name__, a, b)


def test_official_examples():
    for f in RUNGS:
        assert f("2", "3") == "6"
        assert f("123", "456") == "56088"


def test_our_examples():
    for f in RUNGS:
        assert f("38", "7") == "266"
        assert f("234", "56") == "13104"
        assert f("99", "99") == "9801"
        assert f("999", "999") == "998001"
        assert f("12", "3") == "36"


def test_zero():
    for a, b in [("0", "0"), ("0", "456"), ("456", "0"), ("0", "9" * 200)]:
        for f in RUNGS:
            assert f(a, b) == "0"


def test_extreme_lengths():
    check("9" * 200, "9" * 200)
    check("9" * 200, "1")
    check("1", "9" * 200)
    check("1" + "0" * 199, "1" + "0" * 199)


def test_helpers():
    assert times_digit("234", 6) == "1404"
    assert times_digit("234", 0) == "0"
    assert add_strings("1404", "11700") == "13104"


def test_answer_length():
    rng = random.Random(1)
    for _ in range(500):
        a = str(rng.randint(1, 10 ** rng.randint(1, 30)))
        b = str(rng.randint(1, 10 ** rng.randint(1, 30)))
        assert len(a) + len(b) - 1 <= len(multiply(a, b)) <= len(a) + len(b)


def test_rows_walk():
    assert trace_rows("234", "56") == [(6, 0, "1404", "1404"), (5, 1, "11700", "13104")]


def test_add_walk():
    assert trace_add("1404", "11700") == [(4, 0, 0, 4, 0), (0, 0, 0, 0, 0), (4, 7, 0, 1, 1),
                                          (1, 1, 1, 3, 0), (0, 1, 0, 1, 0)]


def test_drop_walk():
    got = [(k, p, after) for _, _, k, p, _, after in trace_drop("234", "56")]
    assert got == [(1, 10, 10), (2, 12, 12), (2, 15, 27), (3, 18, 18), (3, 20, 38), (4, 24, 24)]


def test_carry_walk():
    steps, box = trace_carry("234", "56")
    assert steps == [(4, 24, 4, 2), (3, 40, 0, 4), (2, 31, 1, 3), (1, 13, 3, 1)]
    assert box == [1, 3, 1, 0, 4]


def test_place_value_rule():
    """Box k is worth 10 ** (m + n - 1 - k), and pair (i, j) is worth 10 ** (m - 1 - i + n - 1 - j)."""
    for m in range(1, 7):
        for n in range(1, 7):
            for i in range(m):
                for j in range(n):
                    assert m + n - 1 - (i + j + 1) == (m - 1 - i) + (n - 1 - j)


def test_biggest_box():
    peak = max(t[5] for t in trace_drop("9" * 200, "9" * 200))
    assert peak == 81 * 200 == 16200


def test_biggest_box_during_sweep():
    """The carries push a box past the bound on the products alone."""
    peak = max(v for _, v, _, _ in trace_carry("9" * 200, "9" * 200)[0])
    assert peak > 16200


def test_top_box_is_one_digit():
    for a, b in [("9" * 200, "9" * 200), ("99", "99"), ("12", "3")]:
        assert trace_carry(a, b)[1][0] <= 9


def test_step_counts():
    rows, boxes, strings = count_steps("9" * 200, "9" * 200)
    assert boxes == 200 * 200 + 399
    assert strings == 400
    assert 40000 + 40000 < rows < 40000 + 80000


def test_random_against_oracle():
    rng = random.Random(43)

    def number():
        if rng.random() < 0.08:
            return "0"
        length = rng.choice([1, 2, 3, 4, 8, 20, 60])
        return rng.choice("123456789") + "".join(rng.choice("0123456789") for _ in range(length - 1))

    for _ in range(3000):
        check(number(), number())

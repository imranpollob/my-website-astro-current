import ast
import itertools
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (MASK, MAX, add_columns, add_loop, column_trace, get_sum, loop_trace,  # noqa: E402
                      rounds, to_signed)

RUNGS = [add_columns, get_sum]


@pytest.mark.parametrize("fn", RUNGS)
@pytest.mark.parametrize("a,b,want", [
    (1, 2, 3), (2, 3, 5),                       # the official examples
    (10, 7, 17), (5, -3, 2), (1, -11, -10), (-1, 1, 0), (1, -1, 0),
    (0, 0, 0), (0, 7, 7), (-7, 0, -7), (-4, -9, -13),
    (1000, 1000, 2000), (-1000, -1000, -2000), (1000, -1000, 0), (-1000, 1000, 0), (999, -1000, -1),
])
def test_fixed_cases(fn, a, b, want):
    assert fn(a, b) == want


def test_add_loop_for_non_negative_numbers():
    for a, b in [(1, 2), (2, 3), (11, 6), (0, 0), (0, 9), (1000, 1000), (255, 1), (10, 7)]:
        assert add_loop(a, b) == a + b


def test_add_loop_never_ends_for_a_negative_number():
    pairs = loop_trace(-1, 1, limit=40)
    assert len(pairs) == 41 and pairs[-1][1] != 0          # still carrying after forty rounds
    assert pairs[:5] == [(-1, 1), (-2, 2), (-4, 4), (-8, 8), (-16, 16)]
    # the carry bit climbs one column every round, so it never leaves: b is 2**k, a is -2**k
    assert all(a == -b and b == 1 << k for k, (a, b) in enumerate(pairs))


def test_exact_walk_of_ten_and_seven():
    assert loop_trace(10, 7) == [(10, 7), (13, 4), (9, 8), (1, 16), (17, 0)]
    assert [format(v, "05b") for pair in loop_trace(10, 7) for v in pair] == [
        "01010", "00111", "01101", "00100", "01001", "01000", "00001", "10000", "10001", "00000"]


def test_one_round_of_ten_and_seven():
    a, b = 10, 7
    assert format(a ^ b, "05b") == "01101"             # digits with no carries
    assert format(a & b, "05b") == "00010"             # the columns that make a carry
    assert format((a & b) << 1, "05b") == "00100"      # the carry, one column to the left


def test_exact_column_walk_of_ten_and_seven():
    rows = column_trace(10, 7, 5)
    assert rows == [(0, 1, 0, 1, 0), (1, 1, 0, 0, 1), (0, 1, 1, 0, 1), (1, 0, 1, 0, 1), (0, 0, 1, 1, 0)]
    assert sum(d << i for i, (_, _, _, d, _) in enumerate(rows)) == 17


def test_eight_bit_walks_of_the_negative_cards():
    # -1 + 1 on eight bits: the carry climbs to the top and falls off
    assert loop_trace(-1, 1, 8) == [(255, 1), (254, 2), (252, 4), (248, 8), (240, 16), (224, 32), (192, 64), (128, 128), (0, 0)]
    # 1 + -11 on eight bits
    t = loop_trace(1, -11, 8)
    assert t == [(1, 245), (244, 2), (246, 0)]
    assert [format(v, "08b") for v in t[0]] == ["00000001", "11110101"]
    assert format(1 ^ 245, "08b") == "11110100" and format((1 & 245) << 1, "08b") == "00000010"
    assert format(244 ^ 2, "08b") == "11110110" and format((244 & 2) << 1, "08b") == "00000000"
    assert format(t[-1][0], "08b") == "11110110"
    assert to_signed(246, 8) == -10
    assert format(246 ^ 0xFF, "08b") == "00001001" and ~9 == -10
    # -11 is 11110101 on eight bits
    assert format(-11 & 0xFF, "08b") == "11110101"


def test_numbers_in_the_card_text():
    assert MASK == 2**32 - 1 and MAX == 2**31 - 1
    assert rounds(10, 7) == 4
    assert rounds(1, -1) == rounds(-1, 1) == 32
    assert max(rounds(a, b) for a in range(-1000, 1001) for b in range(-1000, 1001)) == 32
    assert max(rounds(a, b) for a in range(0, 1001) for b in range(0, 1001)) == 11   # longest carry chain is 10 columns


def test_to_signed():
    assert to_signed(0, 8) == 0 and to_signed(127, 8) == 127 and to_signed(128, 8) == -128 and to_signed(255, 8) == -1
    assert to_signed(MASK, 32) == -1 and to_signed(MAX, 32) == MAX and to_signed(MAX + 1, 32) == -(2**31)


def test_no_plus_or_minus_in_the_three_solutions():
    tree = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solution.py")).read())
    for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in {"add_columns", "add_loop", "get_sum"}]:
        for node in ast.walk(fn):
            assert not isinstance(node, (ast.Add, ast.Sub, ast.USub, ast.UAdd)), (fn.name, ast.dump(node))
            if isinstance(node, ast.Call):
                assert getattr(node.func, "id", "") not in {"sum", "abs", "pow"}
    assert "+=" not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solution.py")).read().split("# ----------")[0]


def test_every_pair_in_a_small_range():
    for a, b in itertools.product(range(-40, 41), repeat=2):
        assert get_sum(a, b) == add_columns(a, b) == a + b


def test_every_pair_of_the_range_edges():
    edge = [-1000, -999, -513, -512, -256, -2, -1, 0, 1, 2, 255, 256, 511, 512, 999, 1000]
    for a, b in itertools.product(edge, repeat=2):
        assert get_sum(a, b) == add_columns(a, b) == a + b


def test_random_pairs_against_plain_addition():
    rng = random.Random(150)
    for _ in range(3000):
        a, b = rng.randint(-1000, 1000), rng.randint(-1000, 1000)
        want = a + b
        assert get_sum(a, b) == want and add_columns(a, b) == want, (a, b)
        if a >= 0 and b >= 0:
            assert add_loop(a, b) == want


def test_random_traces_agree():
    rng = random.Random(7)
    for _ in range(1000):
        a, b = rng.randint(-1000, 1000), rng.randint(-1000, 1000)
        t = loop_trace(a, b, 32)
        assert to_signed(t[-1][0], 32) == a + b and t[-1][1] == 0
        assert len(t) <= 33


def test_the_carry_climbs_every_round_and_never_outgrows_the_sum():
    rng = random.Random(11)
    for _ in range(1000):
        a, b = rng.randint(0, 1000), rng.randint(0, 1000)
        t = loop_trace(a, b)
        low = [(y & -y).bit_length() for _, y in t if y]       # position of the lowest one in the carry
        assert all(q > p for p, q in zip(low, low[1:])), (a, b)
        assert all(x + y == a + b and y <= a + b for x, y in t), (a, b)   # the pair keeps its sum

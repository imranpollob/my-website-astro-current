import ast
import math
import os
import random
from fractions import Fraction

import pytest

from solution import (halving_trace, loop_trace, pow_by_halving, pow_by_loop, pow_by_multiplying,
                      pow_half_twice)

RUNGS = [pow_by_multiplying, pow_by_halving, pow_by_loop, pow_half_twice]
FAST = [pow_by_halving, pow_by_loop]
INT_MIN, INT_MAX = -2**31, 2**31 - 1


def close(a, b, rel=1e-9):
    return math.isclose(a, b, rel_tol=rel, abs_tol=1e-12)


def exact(x, n):
    """Independent check: exact rational arithmetic on the float's true value."""
    return float(Fraction(x) ** n)


# ---------- official examples ----------
@pytest.mark.parametrize("x, n, want", [(2.0, 10, 1024.0), (2.1, 3, 9.261), (2.0, -2, 0.25)])
def test_official(x, n, want):
    for f in RUNGS:
        assert round(f(x, n), 5) == want, f.__name__


# ---------- our examples, as the cards show them ----------
def test_card_examples():
    for f in RUNGS:
        assert f(3.0, 4) == 81.0
        assert f(2.0, -3) == 0.125
        assert f(2.0, 13) == 8192.0
        assert f(3.0, 6) == 729.0
        assert f(2.0, 8) == 256.0 == f(2.0, 4) ** 2


def test_huge_power_small_answer():
    for f in FAST:
        assert round(f(1.000001, 2_000_000), 2) == 7.39, f.__name__


# ---------- edge cases from the rules ----------
@pytest.mark.parametrize("x, n, want", [
    (5.0, 0, 1.0), (-7.5, 0, 1.0), (0.0, 5, 0.0), (-2.0, 3, -8.0), (-2.0, 4, 16.0), (-2.0, -3, -0.125),
    (100.0, 2, 10000.0), (-100.0, -1, -0.01),
])
def test_small_edges(x, n, want):
    for f in RUNGS:
        assert close(f(x, n), want), f.__name__


@pytest.mark.parametrize("x, n, want", [
    (1.0, INT_MAX, 1.0), (1.0, INT_MIN, 1.0), (-1.0, INT_MAX, -1.0), (-1.0, INT_MIN, 1.0),
    (2.0, INT_MIN, 0.0), (100.0, INT_MIN, 0.0), (0.5, INT_MAX, 0.0), (0.0, INT_MAX, 0.0),
])
def test_int_limits(x, n, want):
    for f in FAST:
        assert f(x, n) == want, f.__name__


def test_near_one_huge():
    rng = random.Random(7)
    for _ in range(1000):
        n = rng.randint(INT_MIN, INT_MAX)
        x = 1 + rng.uniform(-4e-9, 4e-9)
        want = math.exp(n * math.log(x))
        for f in FAST:
            assert close(f(x, n), want, rel=1e-5), (f.__name__, x, n)


# ---------- random cases, every rung against exact arithmetic ----------
def test_random():
    rng = random.Random(1)
    done = 0
    while done < 3000:
        x = rng.choice([rng.uniform(-100, 100), rng.uniform(-3, 3), float(rng.randint(-10, 10))])
        n = rng.randint(-40, 40)
        if abs(x) < 1e-3 and n <= 0:
            continue
        if x != 0 and n * math.log10(abs(x)) > 4:
            continue
        want = exact(x, n)
        for f in RUNGS:
            assert close(f(x, n), want), (f.__name__, x, n)
        done += 1


# ---------- traces the walks show ----------
def test_halving_trace():
    assert halving_trace(2.0, 13) == [(13, 8192), (6, 64), (3, 8), (1, 2), (0, 1)]


def test_loop_trace():
    assert loop_trace(2.0, 13) == [(13, True, 2, 4), (6, False, 2, 16), (3, True, 32, 256), (1, True, 8192, 65536)]


# ---------- multiplication counts, measured on the real code ----------
def counted():
    """solution.py with every * routed through a counter."""
    class Count(ast.NodeTransformer):
        def visit_BinOp(self, node):
            self.generic_visit(node)
            if isinstance(node.op, ast.Mult):
                return ast.Call(ast.Name("_mul", ast.Load()), [node.left, node.right], [])
            return node

        def visit_AugAssign(self, node):
            self.generic_visit(node)
            if isinstance(node.op, ast.Mult):
                load = ast.Name(node.target.id, ast.Load())
                return ast.Assign([node.target], ast.Call(ast.Name("_mul", ast.Load()), [load, node.value], []))
            return node

    src = open(os.path.join(os.path.dirname(__file__), "solution.py")).read()
    tree = ast.fix_missing_locations(Count().visit(ast.parse(src)))
    tally = [0]

    def _mul(a, b):
        tally[0] += 1
        return a * b

    ns = {"_mul": _mul}
    exec(compile(tree, "solution-counted", "exec"), ns)

    def count(name, x, n):
        tally[0] = 0
        ns[name](x, n)
        return tally[0]

    return count


def test_counts():
    count = counted()
    assert count("pow_by_multiplying", 2.0, 13) == 13
    assert count("pow_by_halving", 2.0, 13) == 7
    assert count("pow_by_loop", 2.0, 13) == 7
    assert count("pow_half_twice", 2.0, 13) == 28
    # the largest number of multiplications the fast rungs ever need in range
    for name in ("pow_by_halving", "pow_by_loop"):
        assert count(name, 1.0, INT_MAX) == 62
        assert count(name, 1.0, INT_MIN) <= 62
    rng = random.Random(3)
    for n in [rng.randint(INT_MIN, INT_MAX) for _ in range(1000)]:
        assert count("pow_by_halving", 1.0, n) <= 62
        assert count("pow_by_loop", 1.0, n) <= 62


def test_halvings_to_zero():
    assert INT_MAX.bit_length() == 31 and (-INT_MIN).bit_length() == 32

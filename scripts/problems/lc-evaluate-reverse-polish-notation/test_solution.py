import math
import random
from fractions import Fraction

import pytest

from solution import (OPS, apply, bug_floor, bug_isdigit, bug_swapped, eval_reduce, eval_rpn, reduce_cost,
                      reduce_once, reduce_rounds, trace)

RUNGS = [eval_reduce, eval_rpn]
LO, HI = -2**31, 2**31 - 1


def exact(op, a, b):
    # straight from the statement, with exact fractions for the division
    if op == "/":
        return math.trunc(Fraction(a, b))
    return {"+": a + b, "-": a - b, "*": a * b}[op]


def brute(tokens):
    # reads the expression from the back: the last token is the root, its right part comes before it, then its left
    items = list(tokens)

    def node():
        t = items.pop()
        if t not in OPS:
            return int(t)
        b = node()
        a = node()
        return exact(t, a, b)

    value = node()
    assert not items
    return value


def check(text, want):
    tokens = text.split()
    assert brute(tokens) == want, text
    for f in RUNGS:
        assert f(tokens) == want, (f.__name__, text)


def test_official_examples():
    check("2 1 + 3 *", 9)
    check("4 13 5 / +", 6)
    check("10 6 9 3 + -11 * / * 17 + 5 +", 22)


def test_strings_on_the_cards():
    check("20 9 4 - / 3 *", 12)     # cover, obvious way, walks
    check("4 9 +", 13)
    check("8 2 3 + *", 40)
    check("7 2 /", 3)
    check("-7 2 /", -3)
    check("6 5 2 - *", 18)          # the mid deck quiz list, finished
    check("20 5 /", 4)
    check("5 20 /", 0)
    check("6 2 -", 4)
    check("5 -11 +", -6)


def test_edge_cases():
    check("7", 7)                    # one number, no operator
    check("-200", -200)
    check("0 5 /", 0)
    check("7 -2 /", -3)
    check("-7 -2 /", 3)
    check("1 2 /", 0)
    check("-1 2 /", 0)
    check("200 200 * 200 * 200 *", 1_600_000_000)
    check("-200 200 * 200 * 200 *", -1_600_000_000)


def test_division_is_exact_at_the_32_bit_edges():
    values = [LO, LO + 1, -46341, -200, -7, -3, -2, -1, 1, 2, 3, 7, 200, 46341, HI - 1, HI]
    rng = random.Random(9)
    values += [rng.randint(LO, HI) for _ in range(200)]
    for a in values + [0]:
        for b in values:
            assert apply("/", a, b) == exact("/", a, b), (a, b)
    for _ in range(100_000):
        a, b = rng.randint(LO, HI), rng.choice([rng.randint(LO, HI), rng.randint(1, 1000)]) or 1
        assert int(a / b) == exact("/", a, b), (a, b)


def test_reduce_rounds_on_the_card():
    assert reduce_rounds("20 9 4 - / 3 *".split()) == [
        ["20", "9", "4", "-", "/", "3", "*"],
        ["20", "5", "/", "3", "*"],
        ["4", "3", "*"],
        ["12"],
    ]


def test_trace_on_the_card():
    assert trace("20 9 4 - / 3 *".split()) == [
        ("push", 0, [20], None),
        ("push", 1, [20, 9], None),
        ("push", 2, [20, 9, 4], None),
        ("op", 3, [20, 5], (9, "-", 4, 5)),
        ("op", 4, [4], (20, "/", 5, 4)),
        ("push", 5, [4, 3], None),
        ("op", 6, [12], (4, "*", 3, 12)),
    ]


def worst_case(n=9_999):
    numbers = (n + 1) // 2
    return ["1"] * numbers + ["+"] * (numbers - 1)


def counted_by_rounds(tokens):
    items, reads = list(tokens), 0
    while len(items) > 1:
        items, r = reduce_once(items)
        reads += r
    return reads


def test_cost_at_the_limit():
    tokens = worst_case()
    assert len(tokens) == 9_999 <= 10_000
    assert reduce_cost(tokens) == sum(range(3, 5_002)) == 12_507_498
    assert counted_by_rounds(tokens) == 12_507_498
    assert eval_reduce(tokens) == eval_rpn(tokens) == 5_000
    assert max(len(e[2]) for e in trace(tokens)) == 5_000


def random_expression(rng, size):
    """A valid expression with `size` numbers whose every value stays in 32 bits."""
    if size == 1:
        v = rng.choice([rng.randint(-200, 200), rng.randint(-9, 9)])
        return [str(v)], v
    k = rng.randint(1, size - 1)
    while True:
        left, a = random_expression(rng, k)
        right, b = random_expression(rng, size - k)
        ops = [o for o in OPS if not (o == "/" and b == 0) and LO <= exact(o, a, b) <= HI]
        if ops:
            op = rng.choice(ops)
            return left + right + [op], exact(op, a, b)


def test_random_against_brute():
    rng = random.Random(1)
    seen = set()
    for _ in range(5_000):
        tokens, want = random_expression(rng, rng.randint(1, 9))
        seen.update(t for t in tokens if t in OPS)
        assert brute(tokens) == want
        for f in RUNGS:
            assert f(tokens) == want, (f.__name__, tokens)
        assert reduce_cost(tokens) == counted_by_rounds(tokens)
        assert trace(tokens)[-1][2] == [want]
    assert seen == set(OPS)


def test_bugs():
    assert eval_rpn("6 2 -".split()) == 4 and bug_swapped("6 2 -".split()) == -4
    assert eval_rpn("-7 2 /".split()) == -3 and bug_floor("-7 2 /".split()) == -4
    assert not "-11".isdigit() and eval_rpn("5 -11 +".split()) == -6
    with pytest.raises(IndexError):
        bug_isdigit("5 -11 +".split())
    for text in ("4 9 +", "7 2 /", "8 2 3 + *"):     # the bugs agree where they should
        assert bug_floor(text.split()) == bug_isdigit(text.split()) == eval_rpn(text.split())

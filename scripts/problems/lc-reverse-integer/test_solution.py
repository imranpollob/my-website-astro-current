import os, random, sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (LIMIT, reverse_integer, reverse_integer_late_check, reverse_integer_text,
                      trace, wrap32)

RUNGS = [reverse_integer_text, reverse_integer]
MAX, MIN = 2 ** 31 - 1, -2 ** 31


def brute(x):
    """Independent reference: move the digits with a list, then check the range."""
    digits = []
    n = -x if x < 0 else x
    while n:
        n, d = divmod(n, 10)
        digits.append(d)
    value = sum(d * 10 ** i for i, d in enumerate(reversed(digits)))
    value = -value if x < 0 else value
    return value if MIN <= value <= MAX else 0


class Int32(int):
    """An int that raises as soon as any arithmetic leaves the signed 32 bit range."""


def _checked(name):
    def op(self, *args):
        out = getattr(int, name)(int(self), *[int(a) for a in args])
        if not MIN <= out <= MAX:
            raise OverflowError(out)
        return Int32(out)
    return op


for _name in ("add", "radd", "sub", "rsub", "mul", "rmul", "floordiv", "rfloordiv", "mod", "rmod", "neg", "abs"):
    setattr(Int32, f"__{_name}__", _checked(f"__{_name}__"))


def random_inputs(seed, per_length=300):
    """Draw by digit length too: uniform 32 bit draws are almost all ten digits long."""
    rng = random.Random(seed)
    out = [rng.randrange(MIN, MAX + 1) for _ in range(2000)]
    for length in range(1, 11):
        low, high = 10 ** (length - 1), min(10 ** length - 1, MAX)
        for _ in range(per_length):
            out.append(rng.choice((1, -1)) * rng.randrange(low, high + 1))
    return out


# official LeetCode examples
OFFICIAL = [(123, 321), (-123, -321), (120, 21)]
# our own examples: the ones the short shows, edges and the two sides of the limit
OWN = [(0, 0), (7, 7), (-7, -7), (305, 503), (-4070, -704), (-407, -704), (100, 1), (-100, -1),
       (1463847412, 2147483641), (-1463847412, -2147483641), (1563847412, 0), (-1563847412, 0),
       (1000000009, 0), (1999999999, 0), (MAX, 0), (MIN, 0), (-MAX, 0), (-2147483412, -2143847412)]


def test_limit():
    assert LIMIT == MAX and -LIMIT - 1 == MIN


@pytest.mark.parametrize("f", RUNGS)
def test_official_examples(f):
    for x, want in OFFICIAL:
        assert f(x) == want, x


@pytest.mark.parametrize("f", RUNGS)
def test_own_examples_and_edges(f):
    for x, want in OWN:
        assert brute(x) == want, x
        assert f(x) == want, x


def test_random_against_brute():
    for x in random_inputs(7):
        want = brute(x)
        assert all(f(x) == want for f in RUNGS), x


def test_near_the_limit():
    rng = random.Random(11)
    near = []
    for _ in range(3000):  # inputs whose reverse lands close to the limit
        target = str(MAX + rng.randrange(-5000, 5000))
        x = int(target[::-1])
        if x <= MAX:
            near += [x, -x]
    assert len(near) > 500
    for x in near:
        assert reverse_integer(x) == reverse_integer_text(x) == brute(x), x


def test_final_rung_never_leaves_the_range():
    """Run the real function on a checked integer: any stored value outside 32 bits raises."""
    with pytest.raises(OverflowError):
        Int32(LIMIT) + 1
    with pytest.raises(OverflowError):
        10 * Int32(214748365)
    for x in random_inputs(23) + [x for x, _ in OWN + OFFICIAL]:
        assert int(reverse_integer(Int32(x))) == brute(x), x


def test_late_check_bug():
    # in Python the late check gives right answers, but it holds values outside the range
    for x in (1563847412, -1563847412, 1463847412):
        assert reverse_integer_late_check(x) == brute(x)
    with pytest.raises(OverflowError):
        reverse_integer_late_check(Int32(1563847412))
    # with 32 bit wrap around, the comparison misses the overflow
    assert wrap32(2147483651) == -2147483645
    assert reverse_integer_late_check(1563847412, wrap32) == -2147483645 != brute(1563847412)


def test_walk_minus_4070():
    t = trace(-4070)
    assert [r[0] for r in t] == [0, 7, 0, 4]
    assert [r[1] for r in t] == [407, 40, 4, 0]
    assert [r[5] for r in t] == [0, 7, 70, 704]
    assert all(r[4] for r in t)
    assert reverse_integer(-4070) == -704


def test_walk_ten_digits():
    t = trace(1563847412)
    assert [r[0] for r in t] == [2, 1, 4, 7, 4, 8, 3, 6, 5, 1]
    assert [r[5] for r in t][:9] == [2, 21, 214, 2147, 21474, 214748, 2147483, 21474836, 214748365]
    assert [r[4] for r in t] == [True] * 9 + [False]
    digit, x_after, before, bound, fits, _ = t[-1]
    assert (digit, x_after, before, bound, fits) == (1, 0, 214748365, 214748364, False)
    assert t[-2][1] == 1


def test_numbers_on_the_cards():
    # the bound for each digit
    assert [(LIMIT - d) // 10 for d in range(10)] == [214748364] * 8 + [214748363] * 2
    # the largest number the text way can build from a 32 bit input
    biggest = int(str(1999999999)[::-1])
    assert biggest == 9999999991 and biggest > 4 * LIMIT
    for x in random_inputs(31, 3000) + [1999999999, 2099999999, 2139999999, 2146999999, MAX, -MAX, MIN]:
        assert int(str(abs(x))[::-1]) <= biggest
    assert (-407) % 10 == 3 and (-407) // 10 == -41
    assert 407 % 10 == 7 and 407 // 10 == 40 and 5 * 10 + 7 == 57
    assert abs(MIN) > MAX and brute(MIN) == 0
    assert 999999999 < LIMIT

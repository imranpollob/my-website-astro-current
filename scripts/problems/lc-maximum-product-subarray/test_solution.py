import random

from solution import (max_product, max_product_biggest_only, max_product_cubic, max_product_order_bug,
                      max_product_running, trace_biggest_only, trace_hi_lo, trace_stretches)

RUNGS = [max_product_cubic, max_product_running, max_product]
OURS = [3, -2, 4, -1, 0, 5, -2]


def prod(s):
    p = 1
    for v in s:
        p *= v
    return p


def spec(nums):
    # straight from the statement: a non-empty run of neighbours; return the largest product
    return max(prod(nums[i:j]) for i in range(len(nums)) for j in range(i + 1, len(nums) + 1))


def check(nums):
    want = spec(nums)
    for f in RUNGS:
        assert f(list(nums)) == want, (f.__name__, nums)
    return want


def test_official_examples():
    assert check([2, 3, -2, 4]) == 6
    assert check([-2, 0, -1]) == 0
    assert prod([-2, -1]) == 2   # the statement's point: this is not a subarray of [-2, 0, -1]


def test_our_example():
    assert check(OURS) == 24
    assert prod(OURS[0:4]) == 24             # the best run is 3, -2, 4, -1
    assert prod([3, 4, 5]) == 60             # skipping neighbours would give more, but it is not a run
    assert prod(OURS[:3]) == -24 and prod(OURS[1:3]) == -8   # the products ending before the minus one
    assert [prod(OURS[s:3]) for s in range(3)] == [-24, -8, 4]
    assert [v * -1 for v in (-24, -8, 4)] == [24, 8, -4]      # a minus one reverses their order


def test_edge_cases():
    assert check([1]) == 1
    assert check([-1]) == -1
    assert check([0]) == 0
    assert check([-3]) == -3                 # a single number is its own product
    assert check([-2, -3]) == 6
    assert check([-2, 3]) == 3
    assert check([-4, -2, -7]) == 14         # all negative: the best pair, not the best single
    assert check([-4, -2, -7, -1]) == 56     # four negatives: all of them
    assert check([-1, -1, -1]) == 1
    assert check([0, 0, 0]) == 0
    assert check([-1, 0, -1]) == 0
    assert check([2, 0, 3]) == 3             # a zero splits the row
    assert check([0, 2]) == 2
    assert check([2, -5, -2, -4, 3]) == 24
    assert check([-10, 10, -10, 10]) == 10000
    assert check([1, 1, 1]) == 1
    assert check([-2, 0, -3, 0, -4]) == 0
    assert check([2, -1, 1, 1]) == 2


def test_rules_numbers():
    n = 20_000
    assert n * (n + 1) // 2 == 200_010_000                    # runs: about 200 million
    assert n * (n + 1) * (n + 2) // 6 == 1_333_533_340_000    # multiplications from scratch: about 1.3 trillion
    assert len(trace_stretches(OURS)) == 28                   # seven numbers, twenty eight runs
    assert 7 * 8 * 9 // 6 == 84                               # multiplications from scratch for seven numbers


def test_stretch_trace():
    ev = trace_stretches(OURS)
    assert ev[:7] == [(0, 0, 3), (0, 1, -6), (0, 2, -24), (0, 3, 24), (0, 4, 0), (0, 5, 0), (0, 6, 0)]
    assert ev[7:13] == [(1, 1, -2), (1, 2, -8), (1, 3, 8), (1, 4, 0), (1, 5, 0), (1, 6, 0)]
    assert [e for e in ev if e[2] == 24] == [(0, 3, 24)]
    assert max(t for _, _, t in ev) == 24
    assert max(abs(t) for _, _, t in ev) == 24                # every cell is at most two characters
    # the starts at the first and second numbers share the same road: their products differ by the front number
    d = dict(((s, e), t) for s, e, t in ev)
    assert d[(0, 3)] == OURS[0] * d[(1, 3)]


def test_hi_lo_trace():
    assert trace_hi_lo(OURS) == [
        (0, 3, None, None, 3, 3, 3),
        (1, -2, -6, -6, -2, -6, 3),
        (2, 4, -8, -24, 4, -24, 4),
        (3, -1, -4, 24, 24, -4, 24),
        (4, 0, 0, 0, 0, 0, 24),
        (5, 5, 0, 0, 5, 0, 24),
        (6, -2, -10, 0, 0, -10, 24),
    ]


def test_hi_lo_are_the_extremes_ending_here():
    rng = random.Random(7)
    for _ in range(800):
        p = [rng.randint(-4, 4) for _ in range(rng.randint(1, 10))]
        for i, x, a, b, hi, lo, best in trace_hi_lo(p):
            ends = [prod(p[s:i + 1]) for s in range(i + 1)]
            assert hi == max(ends) and lo == min(ends)
            assert best == max(prod(p[s:e + 1]) for s in range(i + 1) for e in range(s, i + 1))


def test_biggest_only_fails():
    assert trace_biggest_only(OURS[:4]) == [(0, 3, 3), (1, -2, 3), (2, 4, 4), (3, -1, 4)]
    assert max_product_biggest_only(OURS[:4]) == 4 and max_product(OURS[:4]) == 24
    assert max_product_biggest_only(OURS) == 5 and max_product(OURS) == 24
    assert max_product_biggest_only([2, 3, -2, 4]) == 6    # right on the official example, wrong elsewhere


def test_order_bug():
    assert max_product_order_bug([-2, -2, -2]) == 16 and max_product([-2, -2, -2]) == 4 == spec([-2, -2, -2])
    assert max_product_order_bug(OURS) == 24               # it hides on the main example


def random_nums(rng):
    n = rng.randint(1, 12)
    lo, hi = rng.choice([(-3, 3), (-10, 10), (-4, 1), (-1, 4), (-1, 1), (-2, 2), (0, 3), (-5, -1)])
    return [rng.randint(lo, hi) for _ in range(n)]


def test_random_against_brute():
    rng = random.Random(1)
    neg = zero = 0
    for _ in range(4000):
        p = random_nums(rng)
        want = check(p)
        neg += want < 0
        zero += want == 0
    assert neg > 100 and zero > 100   # negative and zero answers are well exercised


def test_random_bugs_differ_somewhere():
    rng = random.Random(5)
    big = order = 0
    for _ in range(2000):
        p = random_nums(rng)
        big += max_product_biggest_only(p) != spec(p)
        order += max_product_order_bug(p) != spec(p)
    assert big > 50 and order > 50


def test_long_input():
    n = 20_000
    assert max_product([-1] * n) == 1                      # even count of minus ones
    assert max_product([-1] * (n - 1)) == (-1) ** (n - 2)  # odd count: drop one end
    assert max_product([1] * n) == 1
    assert max_product([0] * n) == 0
    p = [0] * n
    p[7_000:7_004] = [10, -10, 10, -10]
    assert max_product(p) == 10_000
    q = [-1, 1] * 10_000
    assert max_product(q) == 1
    rng = random.Random(9)
    r = [rng.choice([-1, 0, 1]) for _ in range(300)]
    assert max_product_running(r) == max_product(r)
    assert max_product_cubic(r[:60]) == max_product(r[:60])

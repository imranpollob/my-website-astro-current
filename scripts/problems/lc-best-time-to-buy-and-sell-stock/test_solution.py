import itertools
import random

from solution import max_profit, max_profit_gap, max_profit_pairs, trace_pairs, trace_window

RUNGS = [max_profit_pairs, max_profit]
OURS = [6, 3, 8, 5, 9, 1, 4]


def spec(prices):
    # straight from the statement: a buy day and a LATER sell day; no profit means 0
    best = 0
    for i, j in itertools.combinations(range(len(prices)), 2):
        best = max(best, prices[j] - prices[i])
    return best


def check(prices):
    want = spec(prices)
    for f in RUNGS:
        assert f(list(prices)) == want, (f.__name__, prices)
    return want


def test_official_examples():
    assert check([7, 1, 5, 3, 6, 4]) == 5
    assert check([7, 6, 4, 3, 1]) == 0


def test_our_example():
    assert check(OURS) == 6
    # best trade: buy day 2 (price 3), sell day 5 (price 9)
    assert max(OURS[j] - OURS[i] for i, j in itertools.combinations(range(7), 2)) == 6
    assert (OURS[1], OURS[4]) == (3, 9)


def test_edge_cases():
    assert check([5]) == 0                    # one day: no later day to sell
    assert check([0]) == 0
    assert check([3, 3, 3, 3]) == 0           # flat prices
    assert check([9, 7, 5, 3]) == 0           # falling prices never go negative
    assert check([1, 2]) == 1                 # smallest trade
    assert check([2, 1]) == 0
    assert check([0, 10 ** 4]) == 10 ** 4     # the largest values allowed
    assert check([10 ** 4, 0, 10 ** 4]) == 10 ** 4
    assert check([2, 4, 1]) == 2              # late low does not matter
    assert check([3, 2, 6, 5, 0, 3]) == 4


def test_gap_bug():
    # the biggest price comes before the smallest: the bug sells before it buys
    assert max_profit_gap(OURS) == 8 and max_profit(OURS) == 6
    assert max_profit_gap([9, 7, 5, 3]) == 6 and max_profit([9, 7, 5, 3]) == 0
    assert max_profit_gap([1, 5]) == 4 == max_profit([1, 5])   # fine when the order happens to fit


def test_rules_numbers():
    n = 100_000
    assert n * (n - 1) // 2 == 4_999_950_000   # about five billion pairs
    assert len(trace_pairs(OURS)) == 21


def test_pairs_trace():
    ev = trace_pairs(OURS)
    assert ev[0] == (0, 1, -3) and ev[5] == (0, 6, -2)
    assert ev[6] == (1, 2, 5) and ev[9] == (1, 5, -2) and ev[10] == (1, 6, 1)
    assert ev[12] == (2, 4, 1)
    assert max(p for _, _, p in ev) == 6
    assert [e for e in ev if e[2] == 6] == [(1, 4, 6)]
    assert (4, 5, -8) in ev and (4, 6, -5) in ev


def test_window_trace():
    assert trace_window(OURS) == [
        (1, 0, "jump", None, 1, 0),
        (2, 1, "profit", 5, 1, 5),
        (3, 1, "profit", 2, 1, 5),
        (4, 1, "profit", 6, 1, 6),
        (5, 1, "jump", None, 5, 6),
        (6, 5, "profit", 3, 5, 6),
    ]


def test_left_is_the_lowest_price_so_far():
    rng = random.Random(7)
    for _ in range(500):
        p = [rng.randint(0, 12) for _ in range(rng.randint(1, 12))]
        for r, l_before, kind, profit, l_after, best in trace_window(p):
            assert p[l_after] == min(p[: r + 1])
            assert (kind == "jump") == (p[r] < min(p[:r]))


def random_prices(rng):
    n = rng.randint(1, 12)
    hi = rng.choice([3, 8, 20, 10 ** 4])
    return [rng.randint(0, hi) for _ in range(n)]


def test_random_against_brute():
    rng = random.Random(1)
    zeros = 0
    for _ in range(4000):
        p = random_prices(rng)
        zeros += check(p) == 0
    assert zeros > 100   # no-profit inputs are well exercised


def test_random_sorted_and_reversed():
    rng = random.Random(2)
    for _ in range(1000):
        p = sorted(rng.randint(0, 50) for _ in range(rng.randint(1, 10)))
        assert check(p) == p[-1] - p[0]
        assert check(p[::-1]) == 0   # non-increasing prices: no trade makes money


def test_long_input():
    n = 100_000
    p = list(range(n, 0, -1))
    assert max_profit(p) == 0
    p = list(range(n))
    assert max_profit(p) == n - 1
    p = [5000] * n
    p[40_000], p[70_000] = 100, 9900
    assert max_profit(p) == 9800
    assert max_profit_pairs(p[:300]) == max_profit(p[:300])

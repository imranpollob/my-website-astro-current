import itertools
import random
import sys

import pytest

from solution import (change, change_memo, change_plain, change_table, count_calls, count_orders,
                      mixes, orders, plain_calls, table_rows)

RUNGS = [change_plain, change_memo, change_table, change]


def brute(amount, coins):
    """Independent check: try every count of every coin."""
    ranges = [range(amount // c + 1) for c in coins]
    return sum(sum(k * c for k, c in zip(counts, coins)) == amount for counts in itertools.product(*ranges))


def brute_orders(amount, coins):
    """Independent check of the order count: every sequence of every length."""
    total = 0
    for n in range(amount + 1):
        total += sum(sum(seq) == amount for seq in itertools.product(coins, repeat=n))
    return total


# ---------- official examples ----------
@pytest.mark.parametrize("amount, coins, want", [(5, [1, 2, 5], 4), (3, [2], 0), (10, [10], 1)])
def test_official(amount, coins, want):
    for f in RUNGS:
        assert f(amount, coins) == want, f.__name__


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f(7, [1, 3, 4]) == 5, f.__name__
    assert brute(7, [1, 3, 4]) == 5
    # the five mixes the problem card draws
    got = sorted(sorted(m, reverse=True) for m in mixes(7, [1, 3, 4]))
    assert got == sorted([[4, 3], [4, 1, 1, 1], [3, 3, 1], [3, 1, 1, 1, 1], [1] * 7])


def test_orders_card():
    # counting every order gives 15, not 5
    assert count_orders(7, [1, 3, 4]) == 15 == brute_orders(7, [1, 3, 4]) == len(orders(7, [1, 3, 4]))
    # four then three and three then four are one mix but two orders
    seqs = orders(7, [1, 3, 4])
    assert [4, 3] in seqs and [3, 4] in seqs
    # the watch-out card: the row filled amount first, and the last cell's three reads
    row = [count_orders(a, [1, 3, 4]) for a in range(8)]
    assert row == [1, 1, 1, 2, 4, 6, 9, 15]
    assert row[6] + row[4] + row[3] == 9 + 4 + 2 == row[7]


def test_edge_cards():
    for f in RUNGS:
        assert f(0, [3, 4]) == 1   # one mix: no coins
        assert f(5, [3, 4]) == 0   # no mix


def test_split_card():
    # think-first card: the five mixes split by "is there a four?"
    m = mixes(7, [1, 3, 4])
    without = [x for x in m if 4 not in x]
    with4 = [x for x in m if 4 in x]
    assert len(without) == 3 and len(with4) == 2
    assert without == mixes(7, [1, 3])
    # take one four out of each and you get exactly the mixes of three
    taken = sorted(sorted(x)[:-1] for x in with4)
    assert taken == sorted(sorted(x) for x in mixes(3, [1, 3, 4]))


def test_table_walk_trace():
    rows = table_rows(7, [1, 3, 4])
    assert rows == [[1, 0, 0, 0, 0, 0, 0, 0],
                    [1, 1, 1, 1, 1, 1, 1, 1],
                    [1, 1, 1, 2, 2, 2, 3, 3],
                    [1, 1, 1, 2, 3, 3, 4, 5]]
    # why it works: the last cell is the cell above plus the cell four to the left
    assert rows[3][7] == rows[2][7] + rows[3][3] == 3 + 2
    # every cell is exactly the number of mixes of those coins
    for n in range(4):
        assert rows[n] == [brute(a, [1, 3, 4][:n]) for a in range(8)]


def test_plain_call_tree():
    calls = plain_calls(7, [1, 3, 4])
    assert len(calls) == 41 == count_calls(7, [1, 3, 4])
    assert len(set(calls)) == 22
    # the tree card: the splits it draws are real calls, in this order
    assert calls[:2] == [(3, 7), (2, 7)]
    for state in [(1, 7), (2, 4), (1, 4), (2, 1), (3, 3), (2, 3), (1, 3), (2, 0)]:
        assert state in calls
    # the cost card: with only ones left, the chain is walked again for each amount that starts one
    starts = [a for (n, a), prev in zip(calls[1:], calls) if n == 1 and prev == (2, a)]
    assert starts == [7, 4, 1, 3]
    assert [calls.count((1, a)) for a in range(8)] == [4, 4, 3, 3, 2, 1, 1, 1]


def test_cost_numbers():
    assert count_calls(500, [1, 3, 4]) == 3_566_807
    assert count_calls(5000, [1, 3, 4]) == 3_481_605_557
    assert count_calls(100, [1, 3, 4]) == len(plain_calls(100, [1, 3, 4]))
    assert 3 * 500 == 1500 and 300 * 5000 == 1_500_000


def test_recursion_too_deep_at_default_limit():
    assert sys.getrecursionlimit() == 1000
    for f in (change_plain, change_memo):
        with pytest.raises(RecursionError):
            f(5000, [1])
    assert change(5000, [1]) == 1
    assert change_table(5000, [1]) == 1


def test_limits():
    coins = list(range(1, 301))
    assert len(coins) == 300
    assert change(5000, coins) == change_table(5000, coins)
    big_even = list(range(2, 602, 2))
    assert change(4999, big_even) == 0  # odd amount, even coins
    assert change(5000, [5000]) == 1
    assert change(0, [5000]) == 1


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(518)
    zero = differs = 0
    for _ in range(1500):
        coins = rng.sample(range(1, 13), rng.randint(1, 4))
        amount = rng.randint(0, 24)
        want = brute(amount, coins)
        for f in RUNGS:
            assert f(amount, coins) == want, (f.__name__, amount, coins)
        zero += want == 0
        differs += count_orders(amount, coins) != want
    assert zero > 150
    assert differs > 500  # the swapped loops are wrong on many inputs


def test_random_orders():
    rng = random.Random(5)
    for _ in range(300):
        coins = rng.sample(range(1, 8), rng.randint(1, 3))
        amount = rng.randint(0, 9)
        assert count_orders(amount, coins) == brute_orders(amount, coins)

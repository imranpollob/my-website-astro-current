import itertools
import random
import sys

import pytest

from solution import (INF, coin_change, coin_change_greedy, coin_change_memo, coin_change_plain,
                      memo_order, plain_calls, table_trace)

RUNGS = [coin_change_plain, coin_change_memo, coin_change]
FAST = [coin_change_memo, coin_change]


def brute(coins, amount):
    """Independent check: try every count of every coin."""
    best = None
    ranges = [range(amount // c + 1) for c in coins]
    for counts in itertools.product(*ranges):
        if sum(k * c for k, c in zip(counts, coins)) == amount:
            n = sum(counts)
            best = n if best is None else min(best, n)
    return -1 if best is None else best


# ---------- official examples ----------
@pytest.mark.parametrize("coins, amount, want", [([1, 2, 5], 11, 3), ([2], 3, -1), ([1], 0, 0)])
def test_official(coins, amount, want):
    for f in RUNGS:
        assert f(coins, amount) == want, f.__name__


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f([1, 4, 5], 8) == 2
    assert brute([1, 4, 5], 8) == 2


def test_greedy_card():
    # biggest first: 5, then 1, 1, 1 is four coins, but 4 + 4 is two
    assert coin_change_greedy([1, 4, 5], 8) == 4
    assert coin_change([1, 4, 5], 8) == 2


def test_problem_card_ways():
    # the problem card: eight ones (8 coins), 5+1+1+1 (4 coins), 4+4 (2 coins)
    assert 8 * 1 == 8 and 5 + 1 + 1 + 1 == 8 and 4 + 4 == 8


def test_impossible_card():
    # coins 4 and 5: seven can never be made
    for f in RUNGS:
        assert f([4, 5], 7) == -1
    dp, _ = table_trace([4, 5], 7)
    assert dp == [0, INF, INF, INF, 1, 1, INF, INF]
    reach = [a for a in range(14) if coin_change([4, 5], a) != -1]
    assert reach == [0, 4, 5, 8, 9, 10, 12, 13]


def test_zero_amount():
    for f in RUNGS:
        assert f([4, 5], 0) == 0
        assert f([7], 0) == 0


# ---------- the traces the walks show ----------
def test_table_walk_trace():
    dp, steps = table_trace([1, 4, 5], 8)
    assert dp == [0, 1, 2, 3, 1, 1, 2, 3, 2]
    winners = {a: (w, v) for a, _, w, v in steps}
    # the cell is set by the first coin that reaches the smallest count (ties keep the first)
    assert winners == {1: (1, 1), 2: (1, 2), 3: (1, 3), 4: (4, 1), 5: (5, 1),
                       6: (1, 2), 7: (1, 3), 8: (4, 2)}
    reads8 = steps[7][1]
    assert reads8 == [(1, 7, 4), (4, 4, 2), (5, 3, 4)]
    # ties shown on the walk: six (coin one and coin five both give two), seven (one and five give three)
    assert [c for c, _, v in steps[5][1] if v == 2] == [1, 5]
    assert [c for c, _, v in steps[6][1] if v == 3] == [1, 5]
    # the reuse card: eight reads four, and four was set by a four coin
    assert winners[8][0] == 4 and winners[4][0] == 4
    # 24 coin checks for amount 8 with three coins
    assert sum(len(r) for _, r, _, _ in steps) == 1 + 1 + 1 + 2 + 3 + 3 + 3 + 3


def test_impossible_walk_trace():
    _, steps = table_trace([4, 5], 7)
    assert steps[6] == (7, [(4, 3, INF), (5, 2, INF)], None, INF)


def test_plain_call_counts():
    count = plain_calls([1, 4, 5], 8)
    assert sum(count) == 35
    assert count == [11, 8, 6, 4, 2, 1, 1, 1, 1]
    assert sum(plain_calls([1, 4, 5], 30)) == 255_904
    # the cost card: amount 50 (counted by recurrence, not by running it)
    calls = [1] * 51
    for a in range(1, 51):
        calls[a] = 1 + sum(calls[a - c] for c in (1, 4, 5) if c <= a)
    assert calls[8] == 35 and calls[30] == 255_904 and calls[50] == 818_598_723


def test_memo_order():
    order, calls, memo, lookups = memo_order([1, 4, 5], 8)
    assert order == [1, 2, 3, 4, 5, 6, 7, 8]  # small to big, as the walk shows
    assert calls == 18
    # 8 calls go down (8 to 1), and 10 are answered from the memo (zero is saved from the start).
    # Four gets three back from its own call down, and only zero from the memo.
    # Five is the first to find two saved answers, one and zero.
    assert lookups == [(1, 0), (4, 0), (5, 1), (5, 0), (6, 2), (6, 1), (7, 3), (7, 2), (8, 4), (8, 3)]
    assert [memo[a] for a in range(9)] == [0, 1, 2, 3, 1, 1, 2, 3, 2]


def test_memo_too_deep_at_default_limit():
    assert sys.getrecursionlimit() == 1000
    with pytest.raises(RecursionError):
        coin_change_memo([1], 10_000)
    assert coin_change([1], 10_000) == 10_000


def test_memo_works_with_raised_limit():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        assert coin_change_memo([1], 10_000) == 10_000
    finally:
        sys.setrecursionlimit(old)


# ---------- limits ----------
def test_huge_coin():
    big = 2**31 - 1
    for f in RUNGS:
        assert f([big], 10) == -1
        assert f([big, 3], 9) == 3
    assert coin_change([big, 1, 7, 10], 10_000) == 1000


def test_limits():
    coins = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]
    assert len(coins) == 12
    assert coin_change(coins, 10_000) == 2
    assert coin_change([7, 11, 13], 10_000) == brute_fast([7, 11, 13], 10_000)


def brute_fast(coins, amount):
    best = None
    a, b, c = coins
    for i in range(amount // c + 1):
        for j in range((amount - i * c) // b + 1):
            rest = amount - i * c - j * b
            if rest % a == 0:
                n = i + j + rest // a
                best = n if best is None else min(best, n)
    return -1 if best is None else best


def test_cost_numbers():
    assert 10_000 * 12 == 120_000
    assert 50 * 3 == 150


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(322)
    impossible = 0
    greedy_wrong = 0
    for _ in range(1500):
        k = rng.randint(1, 4)
        coins = rng.sample(range(1, 13), k)
        if rng.random() < 0.3 and 1 in coins and len(coins) > 1:
            coins.remove(1)
        amount = rng.randint(0, 22)
        want = brute(coins, amount)
        for f in RUNGS:
            assert f(coins, amount) == want, (f.__name__, coins, amount)
        impossible += want == -1
        g = coin_change_greedy(coins, amount)
        greedy_wrong += g != want
    assert impossible > 150
    assert greedy_wrong > 50


def test_random_fast_rungs_larger():
    rng = random.Random(7)
    for _ in range(300):
        coins = rng.sample(range(2, 40), rng.randint(1, 3))
        amount = rng.randint(0, 300)
        want = coin_change(coins, amount)
        assert coin_change_memo(coins, amount) == want
        if len(coins) == 3:
            assert brute_fast(sorted(coins), amount) == want

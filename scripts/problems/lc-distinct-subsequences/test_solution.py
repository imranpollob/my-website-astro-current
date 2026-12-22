import random
import sys
from collections import Counter
from math import comb

import pytest

from solution import (count_calls, num_distinct, num_distinct_grid, num_distinct_memo, num_distinct_picks,
                      num_distinct_plain, num_distinct_wrong_way, one_row_steps, picks_of, plain_calls, table)

RUNGS = [num_distinct_picks, num_distinct_plain, num_distinct_memo, num_distinct_grid, num_distinct]
FAST = [num_distinct_memo, num_distinct_grid, num_distinct]
S, T = "cocoon", "coo"


def brute(s, t):
    """Independent check: every subset of positions as a bit mask, spelled out and compared."""
    n = 0
    for mask in range(1 << len(s)):
        if "".join(ch for i, ch in enumerate(s) if mask >> i & 1) == t:
            n += 1
    return n


# ---------- official examples ----------
@pytest.mark.parametrize("s, t, want", [("rabbbit", "rabbit", 3), ("babgbag", "bag", 5)])
def test_official(s, t, want):
    assert brute(s, t) == want
    for f in RUNGS:
        assert f(s, t) == want, f.__name__


# ---------- our examples ----------
def test_main_example():
    assert brute(S, T) == 4
    for f in RUNGS:
        assert f(S, T) == 4, f.__name__


def test_four_ways_and_piles():
    ways = picks_of(S, T)
    assert ways == [(0, 1, 3), (0, 1, 4), (0, 3, 4), (2, 3, 4)]
    # none uses the final n; three use the last o (position 4), one skips it
    assert all(5 not in w for w in ways)
    assert [w for w in ways if 4 not in w] == [(0, 1, 3)]
    assert len([w for w in ways if 4 in w]) == 3
    # using that o leaves "co" to make from the four letters before it
    assert [w[:2] for w in ways if 4 in w] == picks_of("coco", "co") == [(0, 1), (0, 3), (2, 3)]
    assert picks_of("coco", "coo") == [(0, 1, 3)]


def test_positions_not_words():
    for f in RUNGS:
        assert f("ooo", "o") == 3, f.__name__
        assert f("ooo", "oo") == 3, f.__name__


def test_picks_card():
    assert comb(6, 3) == 20 and len(picks_of(S, T)) == 4
    assert len(str(comb(1000, 500))) == 300


# ---------- edge cases ----------
def test_edges():
    for f in RUNGS:
        assert f("coo", "coo") == 1, f.__name__
        assert f("co", "coo") == 0, f.__name__       # target longer than the word
        assert f("cocoon", "moo") == 0, f.__name__   # a missing letter
        assert f("oc", "co") == 0, f.__name__        # wrong order
        assert f("cocoon", "") == 1, f.__name__      # delete everything
        assert f("", "") == 1, f.__name__
        assert f("", "c") == 0, f.__name__
        assert f("oOo", "o") == 2 and f("oOo", "O") == 1, f.__name__  # case matters


# ---------- the traces the walks show ----------
def test_grid_trace():
    dp = table(S, T)
    assert dp == [
        [1, 0, 0, 0],
        [1, 1, 0, 0],
        [1, 1, 1, 0],
        [1, 2, 1, 0],
        [1, 2, 3, 1],
        [1, 2, 5, 4],
        [1, 2, 5, 4],
    ]
    for i in range(7):
        for j in range(4):
            assert dp[i][j] == brute(S[:i], T[:j])
    # rule card: fourth letter o, target co: 1 above plus 2 on the diagonal
    assert (dp[3][2], dp[3][1], dp[4][2]) == (1, 2, 3)
    assert picks_of("coc", "co") == [(0, 1)] and picks_of("coc", "c") == [(0,), (2,)]
    assert picks_of("coco", "co") == [(0, 1), (0, 3), (2, 3)]
    # rule card: third letter c does not match o, so the cell copies the one above
    assert S[2] == "c" and T[1] == "o" and dp[3][2] == dp[2][2] == 1


def test_one_row_trace():
    writes, rows = one_row_steps(S, T)
    assert rows == table(S, T)[1:]
    assert writes == [(0, 1, 1), (1, 3, 0), (1, 2, 1), (2, 1, 2), (3, 3, 1), (3, 2, 3), (4, 3, 4), (4, 2, 5)]


def test_wrong_direction_trace():
    writes, rows = one_row_steps(S, T, "left")
    # after only "co" it already claims one way to make "coo"
    assert rows[1] == [1, 1, 1, 1] and brute("co", "coo") == 0
    assert writes[:3] == [(0, 1, 1), (1, 2, 1), (1, 3, 1)]
    assert num_distinct_wrong_way(S, T) == 9
    assert num_distinct_wrong_way("co", "coo") == 1


def test_plain_calls():
    calls = plain_calls(S, T)
    assert len(calls) == count_calls(S, T) == 24
    seen = Counter(calls)
    assert seen[3, 2] == 2 and seen[4, 3] == seen[4, 2] == 1
    assert len(plain_calls("coc", "co")) == 6


def test_cost_numbers():
    s, t = "o" * 33, "o" * 16
    want = comb(33, 16)
    assert want == 1_166_803_110 < 2**31 - 1
    for f in FAST:
        assert f(s, t) == want
    assert count_calls("o" * 12, "o" * 5) == len(plain_calls("o" * 12, "o" * 5))
    assert count_calls(s, t) == 4_407_922_859
    assert 33 * 16 == 528
    # a legal input at the limits: the answer is 0, and plain recursion still blows up
    s, t = "o" * 1000, "c" + "o" * 499
    assert num_distinct(s, t) == num_distinct_grid(s, t) == 0
    assert len(str(count_calls(s, t))) == 300


def test_plain_calls_match_recurrence():
    rng = random.Random(3)
    for _ in range(300):
        s = "".join(rng.choice("con") for _ in range(rng.randint(0, 9)))
        t = "".join(rng.choice("con") for _ in range(rng.randint(0, 5)))
        assert len(plain_calls(s, t)) == count_calls(s, t)


# ---------- limits ----------
def test_limits():
    s = "co" * 500
    assert num_distinct(s, s) == num_distinct_grid(s, s) == 1
    assert num_distinct("o" * 1000, "o" * 999) == 1000
    assert num_distinct("o" * 999, "o" * 1000) == 0


def test_memo_deep():
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(30_000)
    try:
        assert num_distinct_memo("o" * 1000, "o" * 999) == 1000
    finally:
        sys.setrecursionlimit(old)


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(115)
    zero = big = 0
    for _ in range(2000):
        letters = "coNn"[: rng.randint(1, 4)]
        s = "".join(rng.choice(letters) for _ in range(rng.randint(0, 9)))
        t = "".join(rng.choice(letters) for _ in range(rng.randint(0, 5)))
        want = brute(s, t)
        for f in RUNGS:
            assert f(s, t) == want, (f.__name__, s, t)
        zero += want == 0
        big += want > 3
    assert zero > 100 and big > 100


def test_random_fast_larger():
    rng = random.Random(7)
    for _ in range(300):
        s = "".join(rng.choice("cont") for _ in range(rng.randint(1, 80)))
        t = "".join(rng.choice("cont") for _ in range(rng.randint(1, 12)))
        assert num_distinct_memo(s, t) == num_distinct_grid(s, t) == num_distinct(s, t)

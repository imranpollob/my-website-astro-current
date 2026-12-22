import itertools
import random

import pytest

from solution import (LOOP_PAIR, N, PAIRS, PAIRS_LOOP, dfs_trace, find_order, find_order_dfs, find_order_rounds,
                      kahn_trace, rounds_trace)

RUNGS = [find_order_rounds, find_order, find_order_dfs]


def valid(n, pairs, order):
    """Is this a full order with every course after the ones it needs?"""
    if sorted(order) != list(range(n)):
        return False
    pos = {c: i for i, c in enumerate(order)}
    return all(pos[b] < pos[a] for a, b in pairs)


def has_order(n, pairs):
    """Independent oracle: try every order of the courses."""
    return any(valid(n, pairs, p) for p in itertools.permutations(range(n)))


def check(n, pairs, possible):
    for f in RUNGS:
        got = f(n, [list(p) for p in pairs])
        if possible:
            assert valid(n, pairs, got), (f.__name__, n, pairs, got)
        else:
            assert got == [], (f.__name__, n, pairs, got)


# ---------- official examples ----------
@pytest.mark.parametrize("n, pairs, accepted", [
    (2, [[1, 0]], [[0, 1]]),
    (4, [[1, 0], [2, 0], [3, 1], [3, 2]], [[0, 1, 2, 3], [0, 2, 1, 3]]),
    (1, [], [[0]]),
])
def test_official(n, pairs, accepted):
    for f in RUNGS:
        assert f(n, pairs) in accepted, f.__name__
    check(n, pairs, True)


# ---------- the cards' example ----------
def test_main_example():
    check(N, PAIRS, True)
    assert find_order_rounds(N, PAIRS) == [2, 4, 1, 5, 3, 0]
    assert find_order(N, PAIRS) == [2, 4, 1, 5, 3, 0]
    assert find_order_dfs(N, PAIRS) == [4, 1, 5, 3, 2, 0]
    assert not valid(N, PAIRS, list(range(N)))          # counting up from zero is not an order


def test_loop_example():
    assert PAIRS_LOOP == PAIRS + [[5, 3]] and LOOP_PAIR == [5, 3]
    assert not has_order(N, PAIRS_LOOP)
    check(N, PAIRS_LOOP, False)


def test_wrong_direction_gives_backwards_order():
    # the watch-out card: build each arrow from a to b instead of from b to a
    flipped = [[b, a] for a, b in PAIRS]
    got = find_order(N, flipped)
    assert got == [0, 3, 2, 1, 5, 4]
    assert not valid(N, PAIRS, got) and valid(N, PAIRS, got[::-1])


# ---------- the traces the walks show ----------
def test_rounds_trace():
    r = rounds_trace(N, PAIRS)
    assert [x[3] for x in r] == [2, 4, 1, 5, 3, 0]
    assert r[0][2] == [0, 1, 3, 5] and r[1][2] == [0, 1, 3, 5] and all(r[0][1])
    assert r[1][1] == [True, True, True, True, True, False]     # only [0,2] changes after taking 2
    assert sum(len(x[1]) for x in r) == 36
    assert [sum(x[1]) for x in r] == [6, 5, 3, 2, 1, 0]


def test_kahn_trace():
    ev = kahn_trace(N, PAIRS)
    assert ev[0] == ("start", [2, 1, 0, 2, 0, 1], [2, 4])
    assert ev[1:] == [
        ("take", 2, [(0, 1, False)], [4]),
        ("take", 4, [(1, 0, True), (5, 0, True)], [1, 5]),
        ("take", 1, [(3, 1, False)], [5]),
        ("take", 5, [(3, 0, True)], [3]),
        ("take", 3, [(0, 0, True)], [0]),
        ("take", 0, [], []),
    ]


def test_kahn_loop_trace():
    ev = kahn_trace(N, PAIRS_LOOP)
    assert ev[0] == ("start", [2, 1, 0, 2, 0, 2], [2, 4])
    assert [e[1] for e in ev[1:]] == [2, 4, 1]
    assert ev[2][2] == [(1, 0, True), (5, 1, False)] and ev[-1][3] == []


def test_dfs_trace():
    ev = dfs_trace(N, PAIRS)
    assert ev == [("enter", 0, None), ("enter", 3, 0), ("enter", 1, 3), ("enter", 4, 1), ("write", 4), ("write", 1),
                  ("enter", 5, 3), ("write", 5), ("write", 3), ("enter", 2, 0), ("write", 2), ("write", 0)]


def test_dfs_loop_trace():
    ev = dfs_trace(N, PAIRS_LOOP)
    assert ev == [("enter", 0, None), ("enter", 3, 0), ("enter", 1, 3), ("enter", 4, 1), ("write", 4), ("write", 1),
                  ("enter", 5, 3), ("loop", 3, 5)]


# ---------- edge cases ----------
def test_no_pairs():
    check(1, [], True)
    check(3, [], True)
    for f in (find_order, find_order_dfs):
        assert f(2000, []) == list(range(2000))


def test_loop_after_a_good_start():
    check(4, [[1, 0], [2, 3], [3, 2]], False)


def test_every_pair_is_a_loop():
    pairs = [[a, b] for a in range(5) for b in range(5) if a != b]
    check(5, pairs, False)


def test_long_chain_at_the_limit():
    pairs = [[i, i + 1] for i in range(1999)]       # course 0 is last: the deepest trail there is
    want = list(range(1999, -1, -1))
    assert find_order(2000, pairs) == want
    assert find_order_dfs(2000, pairs) == want
    assert find_order_rounds(200, [[i, i + 1] for i in range(199)]) == list(range(199, -1, -1))


def test_dense_at_the_limit():
    pairs = [[a, b] for a in range(2000) for b in range(a + 1, 2000)]
    assert len(pairs) == 1_999_000
    assert find_order(2000, pairs) == list(range(1999, -1, -1))


# ---------- random cases against the oracle ----------
def random_case(rng):
    n = rng.randint(1, 6)
    every = [[a, b] for a in range(n) for b in range(n) if a != b]
    if rng.random() < 0.5 and n > 1:                # a hidden order, so that some order surely exists
        hidden = list(range(n))
        rng.shuffle(hidden)
        every = [[a, b] for a, b in every if hidden.index(b) < hidden.index(a)]
    rng.shuffle(every)
    return n, every[:rng.randint(0, min(len(every), 8))]


def test_random_against_oracle():
    rng = random.Random(210)
    yes = no = 0
    for _ in range(2500):
        n, pairs = random_case(rng)
        possible = has_order(n, pairs)
        check(n, pairs, possible)
        yes += possible
        no += not possible
    assert yes > 1000 and no > 300, (yes, no)

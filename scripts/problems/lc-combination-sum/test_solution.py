import itertools
import random
import sys

import pytest

from solution import (combination_sum, combination_sum_forward, combination_sum_no_copy,
                      combination_sum_orders, forward_trace, loop_trace, orders_trace, work)

RUNGS = [combination_sum_orders, combination_sum_forward, combination_sum]
FAST = [combination_sum_forward, combination_sum]


def norm(groups):
    """Order of groups and of numbers inside a group does not matter."""
    return sorted(tuple(sorted(g)) for g in groups)


def brute(candidates, target):
    """Independent check: try every count of every number."""
    ranges = [range(target // c + 1) for c in candidates]
    out = []
    for counts in itertools.product(*ranges):
        if sum(k * c for k, c in zip(counts, candidates)) == target:
            out.append([c for c, k in zip(candidates, counts) for _ in range(k)])
    return out


def ways(candidates, target):
    """Independent count of groups, by a table, for inputs too big for the brute force."""
    dp = [1] + [0] * target
    for c in candidates:
        for a in range(c, target + 1):
            dp[a] += dp[a - c]
    return dp[target]


# ---------- official examples ----------
@pytest.mark.parametrize("cands, target, want", [
    ([2, 3, 6, 7], 7, [[2, 2, 3], [7]]),
    ([2, 3, 5], 8, [[2, 2, 2, 2], [2, 3, 3], [3, 5]]),
    ([2], 1, []),
])
def test_official(cands, target, want):
    for f in RUNGS:
        assert norm(f(list(cands), target)) == norm(want), f.__name__


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert norm(f([3, 4, 5], 10)) == [(3, 3, 4), (5, 5)]
    assert norm(brute([3, 4, 5], 10)) == [(3, 3, 4), (5, 5)]


def test_order_card_and_empty_card():
    for f in RUNGS:
        assert f([4, 6], 5) == []
        assert norm(f([3, 4], 10)) == [(3, 3, 4)]


def test_second_example_think_card():
    for f in RUNGS:
        assert norm(f([3, 4, 5], 9)) == [(3, 3, 3), (4, 5)]


# ---------- edge cases ----------
def test_edges():
    for f in RUNGS:
        assert f([2], 1) == []
        assert f([5], 5) == [[5]]
        assert f([5], 10) == [[5, 5]]
        assert f([7], 5) == []
        assert norm(f([2, 3], 2)) == [(2,)]
        assert f([40], 40) == [[40]]
        assert f([3, 4], 2) == []


def test_unsorted_input_and_input_not_changed():
    for f in RUNGS:
        cands = [5, 3, 4]
        assert norm(f(cands, 10)) == [(3, 3, 4), (5, 5)]
    cands = [5, 3, 4]
    combination_sum(cands, 10)
    assert cands == [5, 3, 4]


def test_answers_independent_lists():
    out = combination_sum([3, 4, 5], 10)
    out[0].append(99)
    assert combination_sum([3, 4, 5], 10)[0] != out[0]


def test_limits():
    # many small numbers, target forty: the deepest group is twenty twos
    for f in FAST:
        groups = f(list(range(2, 12)), 40)
        assert [2] * 20 in groups
        assert len(groups) == ways(list(range(2, 12)), 40)
        assert all(sum(g) == 40 for g in groups)


# ---------- the watch-out bug ----------
def test_no_copy_bug():
    assert combination_sum_no_copy([3, 4, 5], 10) == [[], []]
    assert combination_sum([3, 4, 5], 10) == [[3, 3, 4], [5, 5]]


# ---------- traces behind the figures ----------
def test_orders_trace_card():
    calls, seqs, dead = orders_trace([3, 4, 5], 10)
    assert calls == 17
    assert seqs == [(3, 3, 4), (3, 4, 3), (4, 3, 3), (5, 5)]
    assert (3, 3, 3) and ((3, 3, 3), 1) in dead
    assert len({tuple(sorted(s)) for s in seqs}) == 2


def test_forward_trace_walk():
    ev = forward_trace([3, 4, 5], 10)
    places = [e for e in ev if e[0] == "place"]
    assert len(places) == 11 and len(places) + 1 == 12           # twelve calls with the root
    assert [e for e in ev if e[0] == "found"] == [("found", (3, 3, 4), 0), ("found", (5, 5), 0)]
    assert [e for e in ev if e[0] == "dead"] == [("dead", (3, 3, 3), 1), ("dead", (3, 4), 3), ("dead", (3, 5), 2),
                                                 ("dead", (4, 4), 2), ("dead", (4, 5), 1)]
    kinds = [(e[0], e[1], e[2]) for e in ev]
    assert kinds[:9] == [("place", (3,), 7), ("place", (3, 3), 4), ("place", (3, 3, 3), 1), ("dead", (3, 3, 3), 1),
                         ("undo", (3, 3, 3), 1), ("place", (3, 3, 4), 0), ("found", (3, 3, 4), 0),
                         ("undo", (3, 3, 4), 0), ("undo", (3, 3), 4)]
    assert kinds[9:13] == [("place", (3, 4), 3), ("dead", (3, 4), 3), ("undo", (3, 4), 3), ("place", (3, 5), 2)]
    assert kinds[-4:] == [("place", (5, 5), 0), ("found", (5, 5), 0), ("undo", (5, 5), 0), ("undo", (5,), 5)]


def test_work_counts():
    assert work([3, 4, 5], 10, False)[0] == 12
    assert work([3, 4, 5], 10, True)[0] == 12
    assert work([2, 3, 5, 7, 9], 30, False) == (637, 1291)
    assert work([2, 3, 5, 7, 9], 30, True) == (637, 1009)
    calls, seqs, _ = orders_trace([2, 3, 5, 7, 9], 30)
    assert calls == 120_712 and len(seqs) == 39_105
    assert len(combination_sum([2, 3, 5, 7, 9], 30)) == 73 == ways([2, 3, 5, 7, 9], 30)


def test_loop_trace_card():
    assert loop_trace([3, 4, 5, 7, 9], 0, 4) == [("take", 3), ("take", 4), ("stop", 5)]
    assert loop_trace([3, 4, 5, 7, 9], 0, 2) == [("stop", 3)]


def test_think_card_arithmetic():
    assert 10 - 3 == 7 and 7 - 3 == 4 and 4 - 4 == 0


# ---------- random cases against the brute force ----------
def test_random_small_all_rungs():
    rng = random.Random(39)
    for _ in range(1500):
        n = rng.randint(1, 4)
        cands = rng.sample(range(2, 13), n)
        target = rng.randint(1, 18)
        want = norm(brute(cands, target))
        for f in RUNGS:
            got = f(list(cands), target)
            assert norm(got) == want, (f.__name__, cands, target)
            assert len(norm(got)) == len(got), (f.__name__, cands, target)   # no group twice


def test_random_big_fast_rungs():
    rng = random.Random(40)
    for _ in range(400):
        n = rng.randint(1, 30)
        cands = rng.sample(range(2, 41), n)
        target = rng.randint(1, 40)
        n_ways = ways(cands, target)
        if n_ways >= 150:
            continue                      # the official guarantee: fewer than 150 groups
        for f in FAST:
            got = f(list(cands), target)
            assert len(got) == n_ways, (f.__name__, cands, target)
            assert len({tuple(sorted(g)) for g in got}) == n_ways
            assert all(sum(g) == target and all(x in cands for x in g) for g in got)


def test_rungs_agree_on_medium():
    rng = random.Random(41)
    for _ in range(300):
        cands = rng.sample(range(2, 15), rng.randint(2, 5))
        target = rng.randint(10, 26)
        want = norm(combination_sum_orders(list(cands), target))
        assert norm(combination_sum_forward(list(cands), target)) == want
        assert norm(combination_sum(list(cands), target)) == want

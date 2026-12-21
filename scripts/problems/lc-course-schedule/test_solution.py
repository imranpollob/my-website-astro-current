import itertools
import random
import sys

import pytest

from solution import (LOOP_PAIR, N, PAIRS, PAIRS_LOOP, can_finish, can_finish_walks, kahn_trace, leftover,
                      walk_totals, walk_trace)

RUNGS = [can_finish_walks, can_finish]


def by_orders(n, pairs):
    """Independent oracle: try every order of the courses."""
    for order in itertools.permutations(range(n)):
        pos = {c: i for i, c in enumerate(order)}
        if all(pos[b] < pos[a] for a, b in pairs):
            return True
    return False


# ---------- official examples ----------
@pytest.mark.parametrize("n, pairs, want", [(2, [[1, 0]], True), (2, [[1, 0], [0, 1]], False)])
def test_official(n, pairs, want):
    for f in RUNGS:
        assert f(n, pairs) is want, f.__name__
    assert by_orders(n, pairs) is want


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f(N, PAIRS) is True
    assert by_orders(N, PAIRS)


def test_loop_example():
    for f in RUNGS:
        assert f(N, PAIRS_LOOP) is False
    assert not by_orders(N, PAIRS_LOOP)
    assert PAIRS_LOOP == PAIRS + [[1, 5]] and LOOP_PAIR == [1, 5]


def test_pairs_meaning():
    # [1, 0]: course 1 needs course 0 first. One course needing another, in that direction, is fine.
    for f in RUNGS:
        assert f(2, [[1, 0]]) is True
    assert by_orders(2, [[1, 0]])


# ---------- edge cases ----------
def test_no_pairs():
    for f in RUNGS:
        assert f(1, []) is True
        assert f(2000, []) is True


def test_self_need():
    for f in RUNGS:
        assert f(1, [[0, 0]]) is False
        assert f(3, [[1, 1]]) is False
        assert f(3, [[0, 1], [1, 1]]) is False


def test_loop_not_covering_everything():
    # courses 0 and 1 are fine, 2 and 3 wait on each other, 4 waits behind the loop
    pairs = [[1, 0], [3, 2], [2, 3], [4, 2]]
    for f in RUNGS:
        assert f(5, pairs) is False
    assert not by_orders(5, pairs)


def test_disconnected_good_and_bad():
    pairs = [[1, 0], [3, 2]]
    for f in RUNGS:
        assert f(5, pairs) is True


def test_long_chain_no_recursion_limit():
    n = 2000
    chain = [[i + 1, i] for i in range(n - 1)]
    for f in RUNGS:
        assert f(n, chain) is True
        assert f(n, chain + [[0, n - 1]]) is False
        assert f(n, list(reversed(chain))) is True


def test_dense_limit():
    n = 2000
    rng = random.Random(7)
    pairs = set()
    while len(pairs) < 5000:
        a, b = rng.sample(range(n), 2)
        if a > b:
            pairs.add((a, b))
    pairs = [list(p) for p in sorted(pairs)]
    assert can_finish(n, pairs) is True
    a, b = pairs[0]
    assert can_finish(n, pairs + [[b, a]]) is False       # the reverse pair makes a loop of two
    assert len(pairs) == 5000


def test_limit_check_against_walks():
    n = 300
    rng = random.Random(3)
    pairs = set()
    while len(pairs) < 800:
        a, b = rng.randrange(n), rng.randrange(n)
        pairs.add((a, b))
    pairs = [list(p) for p in sorted(pairs)]
    assert can_finish(n, pairs) == can_finish_walks(n, pairs)


# ---------- the traces the cards show ----------
def test_walk_from_three():
    order, back = walk_trace(N, PAIRS, 3)
    assert order == [5, 1, 0, 2, 4] and back is False


def test_walk_trace_is_the_rungs_walk():
    # the rung answers from exactly these walks
    rng = random.Random(4)
    for _ in range(500):
        n = rng.randint(1, 10)
        pairs = {(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 14))}
        pairs = [list(p) for p in sorted(pairs)]
        loops = any(walk_trace(n, pairs, s)[1] for s in range(n))
        assert can_finish_walks(n, pairs) is (not loops)


def test_walk_finds_the_loop():
    # one more rule: course 1 needs 5, and 5 already needs 1
    order, back = walk_trace(N, PAIRS_LOOP, 1)
    assert back is True and order == [5]
    assert walk_trace(N, PAIRS_LOOP, 5) == ([1], True)
    assert [5, 1] in PAIRS_LOOP and [1, 5] in PAIRS_LOOP
    # a walk from course 3 meets the loop but never comes back to 3: it must be tried from 1 or 5
    order3, back3 = walk_trace(N, PAIRS_LOOP, 3)
    assert back3 is False and order3 == [5, 1, 0, 2, 4]


def test_walk_totals():
    per, total = walk_totals(N, PAIRS)
    assert per == [1, 3, 0, 5, 1, 4, 0] and total == 14
    # course 2 is reached from five of the other courses
    assert sum(1 for s in range(N) if 2 in walk_trace(N, PAIRS, s)[0]) == 5
    # and course 0 from three
    assert sum(1 for s in range(N) if 0 in walk_trace(N, PAIRS, s)[0]) == 3


def test_kahn_walk():
    ev = kahn_trace(N, PAIRS)
    assert ev[0] == ("start", [1, 2, 0, 1, 1, 1, 0], [2, 6])
    takes = [e[1] for e in ev[1:]]
    assert takes == [2, 6, 0, 4, 1, 5, 3]
    assert ev[1][2] == [(0, 0, True), (4, 0, True)] and ev[1][3] == [6, 0, 4]
    assert ev[2][2] == [] and ev[2][3] == [0, 4]
    assert ev[3][2] == [(1, 1, False)] and ev[3][3] == [4]
    assert ev[4][2] == [(1, 0, True)] and ev[4][3] == [1]
    assert ev[5][2] == [(5, 0, True)] and ev[6][2] == [(3, 0, True)] and ev[7][2] == []
    assert len(takes) == N


def test_kahn_walk_with_the_loop():
    ev = kahn_trace(N, PAIRS_LOOP)
    assert ev[0] == ("start", [1, 3, 0, 1, 1, 1, 0], [2, 6])
    takes = [e[1] for e in ev[1:]]
    assert takes == [2, 6, 0, 4]
    assert ev[3][2] == [(1, 2, False)] and ev[4][2] == [(1, 1, False)] and ev[4][3] == []
    left, need = leftover(N, PAIRS_LOOP)
    assert left == [1, 3, 5] and need[1] == 1 and need[3] == 1 and need[5] == 1
    # course 3 is not in the loop, and is still left over
    assert walk_trace(N, PAIRS_LOOP, 3)[1] is False


def test_leftover_each_waits_for_a_leftover():
    # why it works: every course still waiting needs another course that is also still waiting
    rng = random.Random(11)
    for _ in range(1500):
        n = rng.randint(1, 8)
        pairs = {(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))}
        pairs = [list(p) for p in sorted(pairs)]
        left, _ = leftover(n, pairs)
        for c in left:
            assert any(a == c and b in left for a, b in pairs), (n, pairs, c)
        if n <= 7:
            assert (not left) == by_orders(n, pairs)


def test_pair_direction_does_not_change_the_answer():
    # reversing every pair keeps every loop, so the answer is the same (not shown as a bug on the cards)
    rng = random.Random(8)
    for _ in range(500):
        n = rng.randint(1, 8)
        pairs = {(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 12))}
        pairs = [list(p) for p in sorted(pairs)]
        assert can_finish(n, pairs) == can_finish(n, [[b, a] for a, b in pairs])


# ---------- the cost card ----------
def test_cost_numbers():
    assert 2000 * (2000 + 5000) == 14_000_000
    assert 2000 + 5000 == 7000


# ---------- random cases ----------
def test_random_against_orders():
    rng = random.Random(1)
    for _ in range(1500):
        n = rng.randint(1, 6)
        k = rng.randint(0, 9)
        pairs = {(rng.randrange(n), rng.randrange(n)) for _ in range(k)}
        pairs = [list(p) for p in sorted(pairs)]
        rng.shuffle(pairs)
        want = by_orders(n, pairs)
        for f in RUNGS:
            assert f(n, pairs) is want, (f.__name__, n, pairs)


def test_random_rungs_agree_larger():
    rng = random.Random(2)
    for _ in range(1500):
        n = rng.randint(1, 40)
        k = rng.randint(0, 60)
        pairs = {(rng.randrange(n), rng.randrange(n)) for _ in range(k)}
        pairs = [list(p) for p in sorted(pairs)]
        rng.shuffle(pairs)
        assert can_finish_walks(n, pairs) == can_finish(n, pairs), (n, pairs)


def test_random_dag_and_back_edge():
    rng = random.Random(5)
    for _ in range(1000):
        n = rng.randint(2, 30)
        perm = list(range(n))
        rng.shuffle(perm)
        pos = {c: i for i, c in enumerate(perm)}
        pairs = set()
        for _ in range(rng.randint(0, 50)):
            a, b = rng.sample(range(n), 2)
            if pos[b] < pos[a]:
                pairs.add((a, b))
        pairs = [list(p) for p in sorted(pairs)]
        for f in RUNGS:
            assert f(n, pairs) is True

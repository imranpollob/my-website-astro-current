import random

import pytest

from solution import (K, N, TIMES, TIMES_FLIPPED, heap_trace, network_delay, network_delay_rounds,
                      rounds_trace)

RUNGS = [network_delay_rounds, network_delay]


def by_all_pairs(times, n, k):
    """Independent oracle: Floyd-Warshall, the best time between every pair of nodes."""
    INF = float("inf")
    d = [[0 if i == j else INF for j in range(n + 1)] for i in range(n + 1)]
    for u, v, w in times:
        d[u][v] = min(d[u][v], w)
    for m in range(1, n + 1):
        for i in range(1, n + 1):
            for j in range(1, n + 1):
                d[i][j] = min(d[i][j], d[i][m] + d[m][j])
    worst = max(d[k][1:])
    return -1 if worst == INF else worst


def check(times, n, k, want):
    for f in RUNGS:
        assert f(times, n, k) == want, f.__name__
    assert by_all_pairs(times, n, k) == want


# ---------- official examples ----------
@pytest.mark.parametrize("times, n, k, want", [
    ([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2, 2),
    ([[1, 2, 1]], 2, 1, 1),
    ([[1, 2, 1]], 2, 2, -1),
])
def test_official(times, n, k, want):
    check(times, n, k, want)


# ---------- our examples ----------
def test_main_example():
    check(TIMES, N, K, 10)


def test_flipped_link():
    assert TIMES_FLIPPED[0] == [5, 4, 3] and TIMES_FLIPPED[1:] == TIMES[1:]
    check(TIMES_FLIPPED, N, K, -1)


def test_answer_is_the_latest_arrival_not_the_sum():
    locks = [(e[2], e[1]) for e in heap_trace(TIMES, N, K) if e[0] == "lock"]
    assert locks == [(1, 0), (3, 2), (2, 6), (4, 7), (5, 10)]
    assert network_delay(TIMES, N, K) == max(t for _, t in locks) < sum(w for _, _, w in TIMES)


# ---------- edge cases ----------
def test_zero_delays():
    check([[1, 2, 0], [2, 3, 0]], 3, 1, 0)


def test_unreachable_node_with_no_links():
    check([[1, 2, 5]], 3, 1, -1)


def test_start_is_not_node_one():
    check([[3, 1, 4], [3, 2, 1], [2, 1, 1]], 3, 3, 2)


def test_links_both_ways():
    check([[1, 2, 7], [2, 1, 1]], 2, 2, 1)


# ---------- the traces the cards show ----------
def test_rounds_trace():
    got = [[(u, v, new) for u, v, new in r if new is not None] for r in rounds_trace(TIMES, N, K)]
    assert got == [
        [(1, 2, 9), (1, 3, 2)],
        [(2, 4, 10), (3, 2, 6)],
        [(4, 5, 13), (2, 4, 7)],
        [(4, 5, 10)],
        [],
    ]
    assert all(len(r) == len(TIMES) == 6 for r in rounds_trace(TIMES, N, K))
    assert sum(map(len, rounds_trace(TIMES, N, K))) == 30
    assert sum(map(len, got)) == 7


def test_heap_trace():
    assert heap_trace(TIMES, N, K) == [
        ("lock", 0, 1, [(9, 2), (2, 3)], [(2, 3), (9, 2)]),
        ("lock", 2, 3, [(11, 4), (6, 2)], [(6, 2), (9, 2), (11, 4)]),
        ("lock", 6, 2, [(7, 4)], [(7, 4), (9, 2), (11, 4)]),
        ("lock", 7, 4, [(10, 5)], [(9, 2), (10, 5), (11, 4)]),
        ("skip", 9, 2, [(10, 5), (11, 4)]),
        ("lock", 10, 5, [], [(11, 4)]),
        ("skip", 11, 4, []),
    ]


def test_each_link_is_followed_at_most_once():
    assert sum(len(e[3]) for e in heap_trace(TIMES, N, K) if e[0] == "lock") <= len(TIMES)


# ---------- the limits on the cost cards ----------
def test_worst_case_rounds_at_the_limits():
    """100 nodes and 6000 links, listed so that each round only moves the signal one step."""
    n = 100
    chain = [[i, i + 1, 0] for i in range(n - 1, 0, -1)]
    other = [[u, v, 100] for u in range(1, n + 1) for v in range(1, n + 1) if u != v and v != u + 1]
    times = chain + other[:6000 - len(chain)]
    assert len(times) == 6000 and len({(u, v) for u, v, _ in times}) == 6000
    assert len(rounds_trace(times, n, 1)) == n            # 99 rounds that change something, 1 that does not
    assert len(rounds_trace(times, n, 1)) * len(times) == 600_000
    check(times, n, 1, 0)


# ---------- random ----------
def test_random():
    rng = random.Random(743)
    seen = set()
    for _ in range(3000):
        n = rng.randint(2, 8)
        pairs = [(u, v) for u in range(1, n + 1) for v in range(1, n + 1) if u != v]
        chosen = rng.sample(pairs, rng.randint(1, len(pairs)))
        top = rng.choice([1, 5, 100])
        times = [[u, v, rng.randint(0, top)] for u, v in chosen]
        k = rng.randint(1, n)
        want = by_all_pairs(times, n, k)
        for f in RUNGS:
            assert f(times, n, k) == want, (f.__name__, times, n, k)
        assert len(rounds_trace(times, n, k)) <= n
        seen.add(want == -1)
    assert seen == {True, False}

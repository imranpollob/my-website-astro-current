import random
import sys

import pytest

from solution import (EDGES, N, count_components, count_components_marks, count_components_search_all,
                      count_components_wrong, find, marks_trace, search_trace, union_trace, visit_counts)

RUNGS = [count_components_search_all, count_components_marks, count_components]


def oracle(n, edges):
    """Independent check: each town's reachable set as a bitmask, grown until nothing changes."""
    reach = [1 << i for i in range(n)]
    changed = True
    while changed:
        changed = False
        for a, b in edges:
            m = reach[a] | reach[b]
            if reach[a] != m or reach[b] != m:
                reach[a] = reach[b] = m
                changed = True
        for i in range(n):          # merge masks of towns that are in each other's mask
            for j in range(n):
                if reach[i] >> j & 1 and reach[j] != reach[i]:
                    m = reach[i] | reach[j]
                    reach[i] = reach[j] = m
                    changed = True
    return len(set(reach))


# ---------- the two classic examples (the statement is premium, so these are from memory) ----------
@pytest.mark.parametrize("n, edges, want", [
    (5, [[0, 1], [1, 2], [3, 4]], 2),
    (5, [[0, 1], [1, 2], [2, 3], [3, 4]], 1),
])
def test_official(n, edges, want):
    for f in RUNGS:
        assert f(n, edges) == want, f.__name__
    assert oracle(n, edges) == want


# ---------- our example ----------
def test_main_example():
    assert N == 9 and len(EDGES) == 7
    for f in RUNGS:
        assert f(N, EDGES) == 3, f.__name__
    assert oracle(N, EDGES) == 3


# ---------- edge cases ----------
def test_one_town():
    for f in RUNGS:
        assert f(1, []) == 1


def test_no_roads():
    for f in RUNGS[1:]:
        assert f(2000, []) == 2000
    assert count_components_search_all(300, []) == 300


def test_everything_joined():
    path = [[i, i + 1] for i in range(1999)]
    for f in RUNGS[1:]:
        assert f(2000, path) == 1
    star = [[0, i] for i in range(1, 2000)]
    for f in RUNGS[1:]:
        assert f(2000, star) == 1
    assert count_components_search_all(200, [[i, i + 1] for i in range(199)]) == 1


def test_repeated_and_self_roads():
    for f in RUNGS:
        assert f(3, [[0, 1], [0, 1], [1, 0]]) == 2
        assert f(2, [[1, 1]]) == 2


def test_road_order_does_not_matter():
    base = [[0, 1], [2, 3], [1, 2], [5, 6]]
    for f in RUNGS:
        assert f(8, base) == f(8, base[::-1]) == 4


# ---------- the traces the walks show ----------
def test_search_trace():
    tr = search_trace(N, EDGES)
    assert tr[0] == [0, 1, 4, 3, 2]
    assert [set(o) for o in tr[:5]] == [{0, 1, 2, 3, 4}] * 5
    assert tr[5] == [5, 6, 7] and [set(o) for o in tr[5:8]] == [{5, 6, 7}] * 3
    assert tr[8] == [8]
    per, total = visit_counts(N, EDGES)
    assert per == [5, 5, 5, 5, 5, 3, 3, 3, 1] and total == 35


def test_marks_trace():
    starts, skipped = marks_trace(N, EDGES)
    assert starts == [(0, [0, 1, 4, 3, 2]), (5, [5, 6, 7]), (8, [8])]
    assert skipped == [1, 2, 3, 4, 6, 7]


def test_union_trace():
    ev = union_trace(N, EDGES)
    assert [e["merged"] for e in ev] == [True, True, True, True, False, True, True]
    assert [e["groups"] for e in ev] == [8, 7, 6, 5, 5, 4, 3]
    assert ev[0]["after"] == [0, 1, 2, 3, 3, 5, 6, 7, 8]
    assert ev[1]["after"] == [0, 1, 2, 3, 3, 5, 5, 7, 8]
    assert ev[2]["after"] == [0, 0, 2, 3, 3, 5, 5, 7, 8]
    # road [3, 1]: three is a root, one climbs to root zero; the sizes tie (two each), so three stays root
    assert ev[3]["path_a"] == [3] and ev[3]["path_b"] == [1, 0]
    assert ev[3]["after"] == [3, 0, 2, 3, 3, 5, 5, 7, 8] and ev[3]["size"][3] == 4
    # road [4, 0]: four climbs to three, zero climbs to three: same root, nothing changes
    assert ev[4]["path_a"] == [4, 3] and ev[4]["path_b"] == [0, 3]
    assert ev[4]["after"] == ev[3]["after"] and ev[4]["size"] == ev[3]["size"]
    # road [7, 6]: seven is a root of size one, six climbs to five (size two): the smaller goes under
    assert ev[5]["path_a"] == [7] and ev[5]["path_b"] == [6, 5]
    assert ev[5]["after"] == [3, 0, 2, 3, 3, 5, 5, 5, 8]
    # road [2, 4]: two is a root of size one, four climbs to three (size four)
    assert ev[6]["path_a"] == [2] and ev[6]["path_b"] == [4, 3]
    assert ev[6]["after"] == [3, 0, 3, 3, 3, 5, 5, 5, 8]


def test_wrong_count_bug():
    # the parent list ends as [3,0,3,3,3,5,5,5,8]: four different values, but one points at zero, which is not a root
    assert count_components_wrong(N, EDGES) == 4
    assert count_components(N, EDGES) == 3
    parent = [3, 0, 3, 3, 3, 5, 5, 5, 8]
    assert len(set(parent)) == 4
    roots = {find(parent, i) for i in range(N)}
    assert len(roots) == 3


# ---------- random: every rung against the independent oracle ----------
def random_case(rng, maxn=14):
    n = rng.randint(1, maxn)
    m = rng.randint(0, min(2 * n, 25))
    edges = [[rng.randrange(n), rng.randrange(n)] for _ in range(m)]
    return n, edges


def test_random_small():
    rng = random.Random(323)
    for _ in range(1500):
        n, edges = random_case(rng)
        want = oracle(n, edges)
        for f in RUNGS:
            assert f(n, edges) == want, (f.__name__, n, edges)


def test_random_sparse_vs_rung2():
    rng = random.Random(7)
    for _ in range(300):
        n = rng.randint(50, 400)
        m = rng.randint(0, n)
        edges = [sorted(rng.sample(range(n), 2)) for _ in range(m)]
        a = count_components_marks(n, edges)
        assert count_components(n, edges) == a == count_components_search_all(n, edges)


def test_wrong_is_really_wrong_sometimes():
    rng = random.Random(1)
    bad = 0
    for _ in range(300):
        n, edges = random_case(rng)
        if count_components_wrong(n, edges) != oracle(n, edges):
            bad += 1
    assert bad > 0

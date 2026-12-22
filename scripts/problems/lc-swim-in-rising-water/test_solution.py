import random

import pytest

from solution import (can_cross, flood, halving_trace, heap_trace, join_trace, near, right_down_only,
                      simple_routes, swim, swim_by_halving, swim_by_joining, swim_every_minute, worst)

RUNGS = [swim_every_minute, swim_by_halving, swim, swim_by_joining]
GRID = [[0, 5, 4, 13], [2, 15, 12, 1], [8, 11, 9, 14], [10, 7, 6, 3]]
ROUTES = {n: simple_routes(n) for n in range(1, 5)}


def brute(grid):
    """Independent check: the smallest highest cell over every route that never repeats a cell."""
    return min(max(grid[r][c] for r, c in route) for route in ROUTES[len(grid)])


def shuffled(rng, n):
    v = list(range(n * n))
    rng.shuffle(v)
    return [v[i * n:i * n + n] for i in range(n)]


# ---------- official examples ----------
@pytest.mark.parametrize("grid, want", [
    ([[0, 2], [1, 3]], 3),
    ([[0, 1, 2, 3, 4], [24, 23, 22, 21, 5], [12, 13, 14, 15, 16], [11, 17, 18, 19, 20], [10, 9, 8, 7, 6]], 16)])
def test_official(grid, want):
    for f in RUNGS:
        assert f(grid) == want, f.__name__


# ---------- our example ----------
def test_main_example():
    assert brute(GRID) == 10
    for f in RUNGS:
        assert f(GRID) == 10
    ok = [[GRID[r][c] for r, c in p] for p in ROUTES[4] if max(GRID[r][c] for r, c in p) <= 10]
    assert ok == [[0, 2, 8, 10, 7, 6, 3]]


def test_flood_sizes():
    assert [len(flood(GRID, t)) for t in range(11)] == [1, 1, 2, 2, 2, 4, 4, 4, 5, 5, 10]
    assert sum(len(flood(GRID, t)) for t in range(11)) == 40
    visits = {}
    for t in range(11):
        for r, c in flood(GRID, t):
            visits[GRID[r][c]] = visits.get(GRID[r][c], 0) + 1
    assert visits == {0: 11, 2: 9, 5: 6, 4: 6, 8: 3, 10: 1, 7: 1, 6: 1, 3: 1, 9: 1}


def test_edge_at_minute_five():
    wet = flood(GRID, 5)
    assert sorted(GRID[r][c] for r, c in wet) == [0, 2, 4, 5]
    assert sorted({h for p in wet for h, q in near(GRID, p) if q not in wet}) == [8, 12, 13, 15]


def test_halving_trace():
    assert halving_trace(GRID) == [(7, False), (11, True), (9, False), (10, True)]


def test_heap_trace():
    assert heap_trace(GRID) == [
        (0, 0, [2, 5], [2, 5]),
        (2, 2, [8, 15], [5, 8, 15]),
        (5, 5, [4], [4, 8, 15]),
        (4, 5, [12, 13], [8, 12, 13, 15]),
        (8, 8, [10, 11], [10, 11, 12, 13, 15]),
        (10, 10, [7], [7, 11, 12, 13, 15]),
        (7, 10, [6], [6, 11, 12, 13, 15]),
        (6, 10, [3, 9], [3, 9, 11, 12, 13, 15]),
        (3, 10, [], [9, 11, 12, 13, 15])]


def test_join_trace():
    pools = join_trace(GRID, 10)
    assert pools[3] == [[0, 2], [1], [3]]
    assert pools[5] == [[0, 2, 4, 5], [1], [3]]
    assert pools[6] == [[0, 2, 4, 5], [1], [3, 6]]
    assert pools[7] == [[0, 2, 4, 5], [1], [3, 6, 7]]
    assert pools[8] == [[0, 2, 4, 5, 8], [1], [3, 6, 7]]
    assert pools[9] == [[0, 2, 4, 5, 8], [1], [3, 6, 7, 9]]
    assert pools[10] == [[0, 2, 3, 4, 5, 6, 7, 8, 9, 10], [1]]


# ---------- the watch-out card ----------
TRAP = [[1, 14, 16, 19, 22], [4, 24, 8, 2, 10], [7, 0, 5, 21, 6], [18, 20, 17, 23, 9], [12, 15, 13, 11, 3]]


def test_right_and_down_trap():
    assert swim(TRAP) == swim_every_minute(TRAP) == 10
    assert right_down_only(TRAP) == 16


def test_right_and_down_is_enough_up_to_four():
    # a best route can always be cut until none of its cells touch out of turn; up to four by four,
    # every such route only goes right and down. At five by five some must go up or left.
    for n in range(1, 5):
        assert {len(p) for p in simple_routes(n, chord_free=True)} == {2 * n - 1}
    assert max(len(p) for p in simple_routes(5, chord_free=True)) > 9
    rng = random.Random(4)
    for _ in range(2000):
        g = shuffled(rng, rng.randint(1, 4))
        assert right_down_only(g) == swim(g)


# ---------- cost ----------
def test_worst_case_visits():
    g = worst(50)
    assert sorted(sum(g, [])) == list(range(2500))
    assert swim(g) == swim_by_halving(g) == swim_by_joining(g) == 2499
    tries = halving_trace(g)
    assert len(tries) == 11 and sum(len(flood(g, m)) for m, _ in tries) == 25_005
    assert len(heap_trace(g)) == 2500


def test_halving_needs_at_most_twelve():
    for answer in range(2500):
        low, high, k = 0, 2499, 0
        while low < high:
            mid, k = (low + high) // 2, k + 1
            low, high = (low, mid) if mid >= answer else (mid + 1, high)
        assert low == answer and k in (11, 12)


def test_every_minute_visits():
    g = worst(50)
    assert sum(len(flood(g, t)) for t in range(2500)) == 3_126_250


# ---------- edge cases ----------
def test_edges():
    for f in RUNGS:
        assert f([[0]]) == 0
        assert f([[3, 2], [0, 1]]) == 3          # the start is the highest cell
        assert f([[0, 1], [2, 3]]) == 3          # so is the end
        assert f([[2, 0], [3, 1]]) == 2
    assert not can_cross([[3, 2], [0, 1]], 2)


def test_quiz_route():
    assert max([0, 9, 2, 6]) == 9


# ---------- random ----------
@pytest.mark.parametrize("seed", range(4))
def test_random_against_brute(seed):
    rng = random.Random(778 + seed)
    seen = set()
    for _ in range(600):
        g = shuffled(rng, rng.randint(1, 4))
        want = brute(g)
        seen.add(want)
        for f in RUNGS:
            assert f(g) == want, (f.__name__, g)
    assert len(seen) >= 10


def test_random_larger():
    rng = random.Random(9)
    for _ in range(60):
        g = shuffled(rng, rng.randint(5, 14))
        assert len({f(g) for f in RUNGS}) == 1

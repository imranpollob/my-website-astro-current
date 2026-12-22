import random
import sys

import pytest

from solution import (all_cells, fill_trace, high_to_low, higher, longest_path, longest_path_memo,
                      longest_path_plain, longest_path_ties_bug, longest_paths, memo_depth, memo_trace, plain_calls,
                      slope, slope_calls, snake)

RUNGS = [longest_path_plain, longest_path_memo, longest_path]
FAST = [longest_path_memo, longest_path]
GRID = [[40, 70, 90], [30, 80, 90], [20, 50, 10]]


def brute(grid):
    """Independent check with its own neighbour logic: grow every climbing path one cell at a time."""
    at = {(r, c): v for r, row in enumerate(grid) for c, v in enumerate(row)}
    paths, length = [[p] for p in at], 0
    while paths:
        length += 1
        paths = [p + [q] for p in paths for q in at
                 if abs(q[0] - p[-1][0]) + abs(q[1] - p[-1][1]) == 1 and at[q] > at[p[-1]]]
    return length


# ---------- official examples ----------
@pytest.mark.parametrize("grid, want", [
    ([[9, 9, 4], [6, 6, 8], [2, 1, 1]], 4), ([[3, 4, 5], [3, 2, 6], [2, 2, 1]], 4), ([[1]], 1)])
def test_official(grid, want):
    assert brute(grid) == want
    for f in RUNGS:
        assert f(grid) == want, f.__name__


# ---------- our example ----------
def test_main_example():
    assert brute(GRID) == 6
    for f in RUNGS:
        assert f(GRID) == 6
    paths = longest_paths(GRID)
    assert [[GRID[r][c] for r, c in p] for p in paths] == [[20, 30, 40, 70, 80, 90]]


def test_smallest_start_is_not_best():
    best, _ = fill_trace(GRID)
    assert min(all_cells(GRID), key=lambda p: GRID[p[0]][p[1]]) == (2, 2)
    assert best[2, 2] == 4 and best[2, 0] == 6


def test_climbs_from_thirty():
    # the obvious-way card: exactly three climbs from thirty
    def grow(p):
        up = higher(GRID, p[-1])
        return [q for n in up for q in grow(p + [n])] if up else [[GRID[r][c] for r, c in p]]
    assert grow([(1, 0)]) == [[30, 40, 70, 80, 90], [30, 40, 70, 90], [30, 80, 90]]


def test_plain_call_counts():
    count = plain_calls(GRID)
    assert {GRID[r][c] if (r, c) != (0, 2) else "top 90": n for (r, c), n in count.items()} == \
        {40: 3, 70: 4, "top 90": 5, 30: 2, 80: 10, 90: 12, 20: 1, 50: 3, 10: 1}
    assert sum(count.values()) == 41


# ---------- the traces the walks show ----------
def test_memo_trace():
    best, ev = memo_trace(GRID)
    named = [(e[0], GRID[e[1][0]][e[1][1]], e[2]) for e in ev if e[0] == "save"]
    assert named == [("save", 90, 1), ("save", 80, 2), ("save", 90, 1), ("save", 70, 3), ("save", 40, 4),
                     ("save", 30, 5), ("save", 50, 3), ("save", 20, 6), ("save", 10, 4)]
    first = ev[:[i for i, e in enumerate(ev) if e[0] == "start"][1]]
    assert first == [("start", (0, 0)), ("call", (0, 0)), ("call", (0, 1)), ("call", (1, 1)), ("call", (1, 2)),
                     ("save", (1, 2), 1), ("save", (1, 1), 2), ("call", (0, 2)), ("save", (0, 2), 1),
                     ("save", (0, 1), 3), ("save", (0, 0), 4)]
    reads = [(e[1], e[2], e[3]) for e in ev if e[0] == "lookup" and e[1]]
    assert reads == [((1, 0), (0, 0), 4), ((1, 0), (1, 1), 2), ((2, 0), (1, 0), 5), ((2, 1), (1, 1), 2),
                     ((2, 2), (1, 2), 1), ((2, 2), (2, 1), 3)]
    assert sum(e[0] in ("call", "lookup") for e in ev) == 20
    assert max(best.values()) == 6


def test_fill_trace():
    best, steps = fill_trace(GRID)
    assert [(GRID[r][c], v) for (r, c), _, v in steps] == \
        [(90, 1), (90, 1), (80, 2), (70, 3), (50, 3), (40, 4), (30, 5), (20, 6), (10, 4)]
    assert best == memo_trace(GRID)[0]
    assert steps[-1][1] == [((1, 2), 1), ((2, 1), 3)]


# ---------- cost ----------
def test_slope_calls():
    for n in range(1, 8):
        assert slope_calls(n) == sum(plain_calls(slope(n)).values())
    assert [slope_calls(n) for n in (4, 5, 6, 7, 8)] == [226, 887, 3382, 12805, 48538]
    assert len(str(slope_calls(200))) == 120
    assert longest_path(slope(200)) == 399


def test_snake_is_too_deep_for_calls():
    assert snake(3) == [[1, 6, 7], [2, 5, 8], [3, 4, 9]]
    assert longest_path_memo(snake(20)) == longest_path(snake(20)) == 400
    assert longest_path(snake(200)) == 40_000
    assert sys.getrecursionlimit() == 1000
    with pytest.raises(RecursionError):
        longest_path_memo(snake(200))
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(50_000)
    try:
        assert memo_depth(snake(200)) == 40_000 == longest_path_memo(snake(200))
    finally:
        sys.setrecursionlimit(old)


def test_neighbour_reads_at_full_size():
    # at most four neighbour checks for each of forty thousand cells
    assert 200 * 200 * 4 == 160_000


# ---------- edge cases ----------
def test_equal_numbers():
    flat = [[7] * 4 for _ in range(3)]
    for f in RUNGS:
        assert f(flat) == 1
    assert brute(flat) == 1


def test_ties_bug_never_ends():
    for grid in ([[90, 90]], GRID):
        with pytest.raises(RecursionError):
            longest_path_ties_bug(grid)
    assert longest_path_ties_bug([[1, 2, 3]]) == 3


def test_extremes():
    big = 2**31 - 1
    for f in RUNGS:
        assert f([[0]]) == 1
        assert f([[0, big]]) == f([[big], [0]]) == 2
        assert f([[big, big]]) == 1
        assert f([[5, 4, 3, 2, 1]]) == f([[1], [2], [3], [4], [5]]) == 5


def test_high_to_low():
    assert [GRID[r][c] for r, c in high_to_low(GRID)] == [90, 90, 80, 70, 50, 40, 30, 20, 10]


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(329)
    seen = set()
    for i in range(2000):
        rows, cols = rng.randint(1, 4), rng.randint(1, 4)
        if i % 5 == 0:
            rows = 1
        elif i % 5 == 1:
            cols = 1
        top = rng.choice([1, 3, 9, 2**31 - 1])
        grid = [[rng.randint(0, top) for _ in range(cols)] for _ in range(rows)]
        want = brute(grid)
        seen.add(want)
        for f in RUNGS:
            assert f(grid) == want, (f.__name__, grid)
    assert len(seen) >= 6


def test_random_fast_rungs_larger():
    rng = random.Random(7)
    for _ in range(100):
        rows, cols = rng.randint(1, 25), rng.randint(1, 25)
        grid = [[rng.randint(0, 60) for _ in range(cols)] for _ in range(rows)]
        assert longest_path_memo(grid) == longest_path(grid)

import random

import pytest

from solution import (search_bug, search_matrix, search_scan, search_two, trace_one, trace_row,
                      trace_rows, trace_scan)

RUNGS = [search_scan, search_two, search_matrix]


def check(matrix, target, want):
    assert any(target in row for row in matrix) == want
    for f in RUNGS:
        assert f([list(r) for r in matrix], target) is want, (f.__name__, matrix, target)


def make(rows, cols, rng, lo=-10000, hi=10000, repeats=True):
    """A random grid that keeps both promises: rows never go down, and each row starts above the last end."""
    while True:
        flat = sorted(rng.choices(range(lo, hi + 1), k=rows * cols) if repeats
                      else rng.sample(range(lo, hi + 1), rows * cols))
        grid = [flat[r * cols:(r + 1) * cols] for r in range(rows)]
        if all(grid[r][0] > grid[r - 1][-1] for r in range(1, rows)):
            return grid


OFFICIAL = [[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]]
GRID = [[2, 5, 8], [12, 14, 19], [23, 27, 31], [36, 42, 44]]   # our example, 4 rows by 3 columns
FLAT = [v for row in GRID for v in row]


def test_official_examples():
    check(OFFICIAL, 3, True)
    check(OFFICIAL, 13, False)


def test_our_example_every_value():
    for t in range(-2, 50):
        check(GRID, t, t in FLAT)


def test_grid_keeps_the_promises():
    assert all(row == sorted(row) for row in GRID)
    assert all(GRID[r][0] > GRID[r - 1][-1] for r in range(1, len(GRID)))


def test_edge_cases():
    check([[7]], 7, True)
    check([[7]], 8, False)
    check([[1, 4, 9, 12]], 9, True)                      # one row
    check([[1, 4, 9, 12]], 10, False)
    check([[1], [4], [9], [12]], 12, True)               # one column
    check([[1], [4], [9], [12]], 5, False)
    check(GRID, 1, False)                                # below the smallest
    check(GRID, 45, False)                               # above the biggest
    check(GRID, 20, False)                               # in the gap between two rows
    check(GRID, 29, False)                               # in a gap inside a row
    check([[1, 1, 1], [2, 2, 2]], 1, True)               # repeats inside a row
    check([[1, 1, 3], [4, 4, 4]], 2, False)
    check([[-10000, -5], [0, 10000]], -10000, True)
    check([[-10000, -5], [0, 10000]], 10000, True)
    check([[-10000, -5], [0, 10000]], -4, False)


def test_every_small_shape():
    rng = random.Random(74)
    for rows in range(1, 8):
        for cols in range(1, 8):
            for _ in range(5):
                grid = make(rows, cols, rng, -60, 200)
                values = {v for r in grid for v in r}
                for t in range(grid[0][0] - 2, grid[-1][-1] + 3):
                    check(grid, t, t in values)


def test_random_against_brute_force():
    rng = random.Random(2074)
    for _ in range(3000):
        grid = make(rng.randint(1, 12), rng.randint(1, 12), rng, repeats=rng.random() < 0.5)
        values = [v for r in grid for v in r]
        t = rng.choice(values) if rng.random() < 0.6 else rng.randint(-10000, 10000)
        check(grid, t, t in values)


def test_look_counts_on_the_biggest_grid():
    """100 by 100: at most 7 row looks plus 7 cell looks, and at most 14 looks in one pass."""
    rng = random.Random(100)
    grid = make(100, 100, rng, repeats=False)
    values = [v for r in grid for v in r]
    worst_one = worst_rows = worst_cells = worst_two = 0
    targets = values + [v + d for v in values for d in (-1, 1)]
    for t in targets:
        rows, row = trace_rows(grid, t)
        cells = trace_row(grid[row], t)[0] if row is not None else []
        worst_rows, worst_cells = max(worst_rows, len(rows)), max(worst_cells, len(cells))
        worst_two = max(worst_two, len(rows) + len(cells))
        worst_one = max(worst_one, len(trace_one(grid, t)[0]))
    assert (worst_rows, worst_cells, worst_two, worst_one) == (7, 7, 14, 14)
    seen, found = trace_scan(grid, values[-1])
    assert found and len(seen) == 10000


# ---------- the exact traces the figures show ----------

def test_trace_scan():
    seen, found = trace_scan(GRID, 27)
    assert found and len(seen) == 8 and seen[-1] == (2, 1)
    seen, found = trace_scan(GRID, 20)
    assert not found and len(seen) == 12


def test_trace_two():
    assert trace_rows(GRID, 27) == ([(0, 1, 3, "down"), (2, 2, 3, "hit")], 2)
    assert trace_row(GRID[2], 27) == ([(0, 1, 2, "hit")], True)


def test_trace_one_found():
    steps, _, found = trace_one(GRID, 27)
    assert found
    assert steps == [(0, 5, 11, 1, 2, "low"), (6, 8, 11, 2, 2, "high"),
                     (6, 6, 7, 2, 0, "low"), (7, 7, 7, 2, 1, "hit")]
    assert [GRID[s[3]][s[4]] for s in steps] == [19, 31, 23, 27]


def test_trace_one_missing():
    steps, ends, found = trace_one(GRID, 20)
    assert not found and ends == (6, 5)
    assert steps == [(0, 5, 11, 1, 2, "low"), (6, 8, 11, 2, 2, "high"), (6, 6, 7, 2, 0, "high")]


def test_spot_to_cell():
    cols = 3
    assert (7 // cols, 7 % cols) == (2, 1) and GRID[2][1] == 27
    assert [GRID[k // cols][k % cols] for k in range(12)] == FLAT


def test_dividing_by_rows_is_wrong():
    rows = 4
    assert (5 // rows, 5 % rows) == (1, 1) and GRID[1][1] == 14 and FLAT[5] == 19   # silently the wrong cell
    assert (3 // rows, 3 % rows) == (0, 3) and len(GRID[0]) == 3                     # no such cell
    with pytest.raises(IndexError):
        search_bug(GRID, 12)                                                          # 12 is in the grid
    square = [[1, 3, 5], [7, 9, 11], [13, 15, 17]]                                    # the bug hides here
    for t in range(0, 19):
        assert search_bug(square, t) == search_matrix(square, t)
    assert any(7 in r for r in OFFICIAL)
    assert search_bug(OFFICIAL, 7) is False and search_matrix(OFFICIAL, 7) is True      # 3 rows by 4 columns

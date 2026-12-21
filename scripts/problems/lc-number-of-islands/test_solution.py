import copy
import random
import sys

import pytest

sys.dont_write_bytecode = True
from solution import (DIRS, can_flood, count_islands, count_islands_recursive, count_islands_sweeps,  # noqa: E402
                      count_islands_wrap_bug, flood, flood_order, queue_trace, recursion_depth,
                      scan_trace, snake, sweep_count, sweep_trace)

RUNGS = [count_islands_sweeps, count_islands_recursive, count_islands]


def G(*rows):
    return [list(r) for r in rows]


def reference(grid):
    """An independent count: union-find over land cells (not a rung, only a check)."""
    rows, cols = len(grid), len(grid[0])
    parent = {(r, c): (r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "1"}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for (r, c) in list(parent):
        for nr, nc in ((r + 1, c), (r, c + 1)):
            if (nr, nc) in parent:
                parent[find((r, c))] = find((nr, nc))
    return len({find(x) for x in parent})


# ---------- the official LeetCode examples ----------
OFFICIAL = [
    (G("11110", "11010", "11000", "00000"), 1),
    (G("11000", "11000", "00100", "00011"), 3),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid,expected", OFFICIAL)
def test_official(rung, grid, expected):
    assert rung(grid) == expected


# ---------- our example, the one the short uses ----------
EXAMPLE = G("110001", "010101", "011100", "000010", "100011")


@pytest.mark.parametrize("rung", RUNGS)
def test_example(rung):
    assert rung(EXAMPLE) == 4


# ---------- edge cases from "The problem" ----------
EDGES = [
    (G("1"), 1),
    (G("0"), 0),
    (G("000", "000"), 0),
    (G("111", "111", "111"), 1),
    (G("10", "01"), 2),            # a corner touch is not a link
    (G("01", "10"), 2),
    (G("10101"), 3),               # one row
    (G("1", "0", "1", "1"), 2),    # one column
    (G("101", "010", "101"), 5),   # five single cells, all corner touches
    (G("111", "101", "111"), 1),   # a ring around a hole
    (G("1", "1", "1"), 1),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid,expected", EDGES)
def test_edges(rung, grid, expected):
    assert rung(grid) == expected


@pytest.mark.parametrize("rung", RUNGS)
def test_input_is_not_changed(rung):
    g = G("110001", "010101", "011100", "000010", "100011")
    before = copy.deepcopy(g)
    rung(g)
    assert g == before


# ---------- random cases against the independent count ----------
def test_random_all_rungs_agree():
    rng = random.Random(200)
    for _ in range(1500):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        p = rng.choice([0.2, 0.4, 0.5, 0.6, 0.8])
        g = [["1" if rng.random() < p else "0" for _ in range(cols)] for _ in range(rows)]
        want = reference(g)
        assert count_islands_sweeps(g) == want, g
        assert count_islands_recursive(g) == want, g
        assert count_islands(g) == want, g


def test_random_bigger_grids_fast_rungs():
    rng = random.Random(7)
    for _ in range(200):
        rows, cols = rng.randint(8, 30), rng.randint(8, 30)
        p = rng.choice([0.3, 0.5, 0.6])
        g = [["1" if rng.random() < p else "0" for _ in range(cols)] for _ in range(rows)]
        assert count_islands(g) == count_islands_recursive(g) == count_islands_sweeps(g) == reference(g)


# ---------- the exact traces the walks show ----------
def test_sweep_trace_on_the_example():
    states, changes = sweep_trace(EXAMPLE)
    assert states[0] == [[1, 2, 0, 0, 0, 6], [0, 8, 0, 10, 0, 12], [0, 14, 15, 16, 0, 0],
                         [0, 0, 0, 0, 23, 0], [25, 0, 0, 0, 29, 30]]
    assert states[1] == [[1, 1, 0, 0, 0, 6], [0, 1, 0, 10, 0, 6], [0, 1, 1, 1, 0, 0],
                         [0, 0, 0, 0, 23, 0], [25, 0, 0, 0, 23, 23]]
    assert states[2] == [[1, 1, 0, 0, 0, 6], [0, 1, 0, 1, 0, 6], [0, 1, 1, 1, 0, 0],
                         [0, 0, 0, 0, 23, 0], [25, 0, 0, 0, 23, 23]]
    assert states[3] == states[2]
    assert sweep_count(EXAMPLE) == 3
    assert changes[1] == [(1, 3)] and changes[2] == []
    assert len({v for row in states[-1] for v in row if v}) == 4


def test_scan_trace_on_the_example():
    islands, skipped = scan_trace(EXAMPLE)
    assert [s for s, _ in islands] == [(0, 0), (0, 5), (3, 4), (4, 0)]
    assert [len(o) for _, o in islands] == [7, 2, 3, 1]
    assert islands[0][1] == [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (2, 3), (1, 3)]
    assert islands[2][1] == [(3, 4), (4, 4), (4, 5)]
    assert skipped == 9                       # land cells the scan meets that are already seen
    assert sum(len(o) for _, o in islands) == 13


def test_flood_order_matches_recursive_order_on_a_path():
    # the example's big island is a path, so the queue and the recursion visit it in the same order
    order, ring = flood_order(EXAMPLE, 0, 0)
    seen, rec = set(), []

    def go(r, c):
        seen.add((r, c))
        rec.append((r, c))
        for dr, dc in DIRS:
            if can_flood(EXAMPLE, seen, r + dr, c + dc):
                go(r + dr, c + dc)

    go(0, 0)
    assert order == rec
    assert [ring[c] for c in order] == [0, 1, 2, 3, 4, 5, 6]


PLUS = G("010", "111", "010")


def test_queue_trace_on_the_plus_island():
    steps = queue_trace(PLUS, 0, 1)
    assert steps == [((0, 1), [(1, 1)], [(1, 1)]),
                     ((1, 1), [(2, 1), (1, 2), (1, 0)], [(2, 1), (1, 2), (1, 0)]),
                     ((2, 1), [], [(1, 2), (1, 0)]),
                     ((1, 2), [], [(1, 0)]),
                     ((1, 0), [], [])]
    order, ring = flood_order(PLUS, 0, 1)
    assert order == [(0, 1), (1, 1), (2, 1), (1, 2), (1, 0)]
    assert ring == {(0, 1): 0, (1, 1): 1, (2, 1): 2, (1, 2): 2, (1, 0): 2}


def test_flood_marks_exactly_one_island():
    seen = set()
    flood(EXAMPLE, seen, 0, 0)
    assert seen == {(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (2, 3), (1, 3)}
    assert (3, 4) not in seen          # the corner touch does not link


# ---------- the cost and "too deep" claims ----------
def test_sweeps_on_a_snake_follow_n_squared_over_four():
    for n in range(5, 62, 4):
        g = snake(n)
        assert sweep_count(g) == (n * n - 2 * n + 9) // 4, n
        assert count_islands_sweeps(g) == 1


def test_snake_shape_and_depth():
    g = snake(31)
    cells = sum(row.count("1") for row in g)
    assert cells == 16 * 31 + 15
    assert recursion_depth(g) == cells      # one long chain: every cell is one call deeper


def test_big_snake_crashes_the_recursive_rung_but_not_the_queue():
    g = snake(300)
    land = sum(row.count("1") for row in g)
    assert land == 150 * 300 + 150          # 45,150 cells in one island
    assert sys.getrecursionlimit() < 5000
    with pytest.raises(RecursionError):
        count_islands_recursive(g)
    assert count_islands(g) == 1


def test_all_land_at_the_limit():
    g = [["1"] * 300 for _ in range(300)]
    assert count_islands(g) == 1
    with pytest.raises(RecursionError):
        count_islands_recursive(g)


def test_all_water_and_checkerboard_at_the_limit():
    assert count_islands([["0"] * 300 for _ in range(300)]) == 0
    board = [["1" if (r + c) % 2 == 0 else "0" for c in range(300)] for r in range(300)]
    assert count_islands(board) == 45000


# ---------- the "Watch out" claim: a missing lower bound wraps round ----------
def test_wrap_bug():
    g = G("0101", "0000", "0111")
    assert count_islands(g) == 3
    assert count_islands_wrap_bug(g) == 2      # the flood from the top left cell leaks through row minus one
    with pytest.raises(IndexError):
        count_islands_wrap_bug(G("010", "010", "010"))   # a column of land wraps until the index runs out

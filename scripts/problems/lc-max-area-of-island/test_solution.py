import copy
import random
import sys

import pytest

sys.dont_write_bytecode = True
import solution  # noqa: E402
from solution import (area_from, max_area, max_area_every_cell, max_area_late_mark,  # noqa: E402
                      max_area_recursive, measure, recursion_trace, scan_trace, stack_trace,
                      visits_every_cell)

RUNGS = [max_area_every_cell, max_area_recursive, max_area]


def G(*rows):
    return [[int(ch) for ch in row] for row in rows]


def reference(grid, diagonals=False):
    """An independent answer: union-find over land cells (not a rung, and it shares no helper)."""
    parent = {(r, c): (r, c) for r, row in enumerate(grid) for c, v in enumerate(row) if v == 1}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    steps = [(0, 1), (1, 0)] + ([(1, 1), (1, -1)] if diagonals else [])
    for r, c in list(parent):
        for dr, dc in steps:
            if (r + dr, c + dc) in parent:
                parent[find((r, c))] = find((r + dr, c + dc))
    sizes = {}
    for x in parent:
        root = find(x)
        sizes[root] = sizes.get(root, 0) + 1
    return max(sizes.values(), default=0)


# ---------- the official LeetCode examples ----------
OFFICIAL = [
    (G("0010000100000", "0000000111000", "0110100000000", "0100110010100",
       "0100110011100", "0000000000100", "0000000111000", "0000000110000"), 6),
    (G("00000000"), 0),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid,expected", OFFICIAL)
def test_official(rung, grid, expected):
    assert rung(grid) == expected


# ---------- our example, the one the short uses ----------
EXAMPLE = G("111001", "000101", "101110", "100100", "110011")
PLUS_CELLS = [(1, 3), (2, 2), (2, 3), (2, 4), (3, 3)]


@pytest.mark.parametrize("rung", RUNGS)
def test_example(rung):
    assert rung(EXAMPLE) == 5


def test_corners_would_change_the_answer():
    assert reference(EXAMPLE) == 5
    assert reference(EXAMPLE, diagonals=True) == 12
    # exactly three corner touches join four of the five islands
    islands, _ = scan_trace(EXAMPLE)
    owner = {cell: k for k, (_, order) in enumerate(islands) for cell in order}
    touches = {(a, b) for a in owner for b in owner
               if a < b and abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1 and owner[a] != owner[b]}
    assert touches == {((0, 2), (1, 3)), ((1, 5), (2, 4)), ((3, 3), (4, 4))}
    assert {owner[c] for t in touches for c in t} == {0, 1, 2, 4}


# ---------- edge cases ----------
EDGES = [
    (G("1"), 1),
    (G("0"), 0),
    (G("000", "000"), 0),
    (G("111", "111", "111"), 9),
    (G("10", "01"), 1),            # a corner touch is not a link
    (G("11011"), 2),               # one row, two islands of the same size
    (G("1", "0", "1", "1"), 2),    # one column
    (G("111", "101", "111"), 8),   # a ring around water
    (G("1101111"), 4),             # the bigger island comes last
    (G("1111011"), 4),             # the bigger island comes first
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid,expected", EDGES)
def test_edges(rung, grid, expected):
    assert rung(grid) == expected


@pytest.mark.parametrize("rung", RUNGS + [max_area_late_mark])
def test_input_is_not_changed(rung):
    g = copy.deepcopy(EXAMPLE)
    rung(g)
    assert g == EXAMPLE


# ---------- random cases against the independent answer ----------
def test_random_all_rungs_agree():
    rng = random.Random(695)
    for _ in range(3000):
        rows, cols = rng.randint(1, 7), rng.randint(1, 7)
        p = rng.choice([0.2, 0.4, 0.5, 0.6, 0.8, 0.95])
        g = [[1 if rng.random() < p else 0 for _ in range(cols)] for _ in range(rows)]
        want = reference(g)
        for rung in RUNGS:
            assert rung(g) == want, (rung.__name__, g)


def test_random_bigger_grids():
    rng = random.Random(7)
    for _ in range(200):
        rows, cols = rng.randint(8, 25), rng.randint(8, 25)
        p = rng.choice([0.3, 0.5, 0.65])
        g = [[1 if rng.random() < p else 0 for _ in range(cols)] for _ in range(rows)]
        want = reference(g)
        for rung in RUNGS:
            assert rung(g) == want, (rung.__name__, g)


# ---------- the exact traces the walks show ----------
def test_scan_trace_on_the_example():
    islands, bests = scan_trace(EXAMPLE)
    assert [s for s, _ in islands] == [(0, 0), (0, 5), (1, 3), (2, 0), (4, 4)]
    assert [len(o) for _, o in islands] == [3, 2, 5, 4, 2]
    assert bests == [3, 3, 5, 5, 5]
    assert sorted(islands[2][1]) == PLUS_CELLS
    assert sorted(islands[3][1]) == [(2, 0), (3, 0), (4, 0), (4, 1)]


def test_recursion_trace_on_the_plus_island():
    a, b, c, d, e = (1, 3), (2, 3), (3, 3), (2, 4), (2, 2)
    assert recursion_trace(EXAMPLE, *a) == [
        ("call", a, None),
        ("call", b, a),
        ("call", c, b), ("return", c, b, 1),
        ("call", d, b), ("return", d, b, 1),
        ("call", e, b), ("return", e, b, 1),
        ("return", b, a, 4),
        ("return", a, None, 5),
    ]
    assert area_from(EXAMPLE, set(), *a) == 5


def test_stack_trace_on_the_plus_island():
    a, b, c, d, e = (1, 3), (2, 3), (3, 3), (2, 4), (2, 2)
    assert stack_trace(EXAMPLE, *a) == [
        (a, [b], [b], 1),
        (b, [c, d, e], [c, d, e], 2),
        (e, [], [c, d], 3),
        (d, [], [c], 4),
        (c, [], [], 5),
    ]
    assert measure(EXAMPLE, set(), *a) == 5


# ---------- every number on the cost cards ----------
def test_visits_on_the_example():
    assert sum(map(sum, EXAMPLE)) == 16
    assert visits_every_cell(EXAMPLE) == 9 + 4 + 25 + 16 + 4 == 58


def test_plus_island_is_measured_from_each_of_its_cells():
    assert [measure(EXAMPLE, set(), r, c) for r, c in PLUS_CELLS] == [5] * 5


def test_visits_on_a_full_grid_follow_cells_squared():
    for n in (1, 2, 5, 12):
        assert visits_every_cell([[1] * n for _ in range(n)]) == (n * n) ** 2


def test_full_grid_at_the_limit():
    full = [[1] * 50 for _ in range(50)]
    assert visits_every_cell(full) == 6_250_000
    assert max_area(full) == 2500


# ---------- the recursion claim ----------
def depth_of(grid):
    deepest = depth = 0
    limit = sys.getrecursionlimit()

    def profile(frame, event, arg):
        nonlocal deepest, depth
        if frame.f_code is area_from.__code__:
            if event == "call":
                depth += 1
                deepest = max(deepest, depth)
            elif event == "return":
                depth -= 1

    sys.setrecursionlimit(20_000)
    sys.setprofile(profile)
    try:
        max_area_recursive(grid)
    finally:
        sys.setprofile(None)
        sys.setrecursionlimit(limit)
    return deepest


def test_recursion_is_too_deep_on_a_full_grid():
    full = [[1] * 50 for _ in range(50)]
    assert depth_of(full) == 2501             # 2,500 calls waiting on each other, plus one last check
    assert sys.getrecursionlimit() == 1000      # Python's default
    with pytest.raises(RecursionError):
        max_area_recursive(full)
    assert max_area(full) == 2500


def test_side_checks_on_a_full_grid(monkeypatch):
    calls = []
    real = solution.new_land
    monkeypatch.setattr(solution, "new_land", lambda *a: calls.append(a) or real(*a))
    assert max_area([[1] * 50 for _ in range(50)]) == 2500
    scan_checks = 2500                          # one per cell from the outer loops
    assert len(calls) - scan_checks == 10_000   # four sides for each of the 2,500 cells taken


# ---------- the "Watch out" claim: marking on pop counts a cell twice ----------
def test_late_mark_bug():
    square = G("11", "11")
    assert max_area(square) == 4
    assert max_area_late_mark(square) == 5
    a, b, c, d = (0, 0), (1, 0), (0, 1), (1, 1)
    assert stack_trace(square, 0, 0, late=True) == [
        (a, [b, c], [b, c], 1),
        (c, [d], [b, d], 2),
        (d, [b], [b, b], 3),
        (b, [], [b], 4),
        (b, [], [], 5),
    ]

import random
import sys

import pytest

from solution import (flood, mark_order, near, on_edge, regions, search, solve, solve_brute,
                      solve_by_region, solve_wrong_order)

RUNGS = [solve_brute, solve_by_region, solve]


def grid(*rows):
    return [list(r) for r in rows]


def run(f, board):
    b = [row[:] for row in board]
    assert f(b) is None  # in place, returns nothing
    return b


def reference(board):
    """Independent check with no search: relax 'this O is safe' until nothing changes."""
    m, n = len(board), len(board[0])
    safe = [[board[r][c] == "O" and (r in (0, m - 1) or c in (0, n - 1)) for c in range(n)] for r in range(m)]
    changed = True
    while changed:
        changed = False
        for r in range(m):
            for c in range(n):
                if board[r][c] == "O" and not safe[r][c] and any(safe[a][b] for a, b in near(board, r, c)):
                    safe[r][c] = changed = True
    return [["O" if safe[r][c] else "X" for c in range(n)] for r in range(m)]


# ---------- official examples ----------
OFFICIAL = [
    (grid("XXXX", "XOOX", "XXOX", "XOXX"), grid("XXXX", "XXXX", "XXXX", "XOXX")),
    (grid("X"), grid("X")),
]


@pytest.mark.parametrize("board, want", OFFICIAL)
def test_official(board, want):
    for f in RUNGS:
        assert run(f, board) == want, f.__name__
    assert reference(board) == want


# ---------- our example, the one every figure shows ----------
OURS = grid("XXXXXX", "XOXOXX", "XOOXOX", "XXXOOX", "OXXOXX", "XXXOXX")
OURS_ANSWER = grid("XXXXXX", "XXXXXX", "XXXXOX", "XXXOOX", "OXXOXX", "XXXOXX")
TRAPPED = [(1, 1), (1, 3), (2, 1), (2, 2)]
SAFE = [(2, 4), (3, 3), (3, 4), (4, 0), (4, 3), (5, 3)]


def cells(board, letter):
    return [(r, c) for r, row in enumerate(board) for c, v in enumerate(row) if v == letter]


def test_our_example():
    for f in RUNGS:
        assert run(f, OURS) == OURS_ANSWER, f.__name__
    assert reference(OURS) == OURS_ANSWER
    assert cells(OURS_ANSWER, "O") == SAFE
    assert sorted(set(cells(OURS, "O")) - set(SAFE)) == TRAPPED
    assert len(cells(OURS, "O")) == 10


def test_problem_cards():
    found = regions(OURS)
    assert [(len(cs), safe) for cs, safe in found] == [(3, False), (1, False), (5, True), (1, True)]
    big = found[2][0]
    assert sorted(big) == [(2, 4), (3, 3), (3, 4), (4, 3), (5, 3)]
    assert [p for p in big if on_edge(OURS, *p)] == [(5, 3)]  # only one of the five is on the edge
    # the lone O touches a safe O at a corner only
    assert OURS[1][3] == "O" and OURS[2][4] == "O" and OURS[1][4] == OURS[2][3] == "X"


def test_think_first_cell():
    assert OURS[1][4] == OURS[2][3] == OURS[2][5] == "X" and OURS[3][4] == "O"


def test_obvious_way_trace():
    assert search(OURS, 2, 4) == (True, [(2, 4), (3, 4), (3, 3), (4, 3), (5, 3)])
    assert search(OURS, 1, 1) == (False, [(1, 1), (2, 1), (2, 2)])
    # every cell of that region walks the very same three cells: nine visits
    walks = [search(OURS, r, c)[1] for r, c in [(1, 1), (2, 1), (2, 2)]]
    assert all(sorted(w) == [(1, 1), (2, 1), (2, 2)] for w in walks)
    assert sum(len(w) for w in walks) == 9


def test_region_walk_visits_each_o_once():
    walked = [p for cs, _ in regions(OURS) for p in cs]
    assert len(walked) == len(set(walked)) == 10


def test_mark_order_trace():
    assert mark_order(OURS) == [(4, 0), (5, 3), (4, 3), (3, 3), (3, 4), (2, 4)]
    b = [row[:] for row in OURS]
    flood(b, 5, 3)
    assert cells(b, "S") == [(2, 4), (3, 3), (3, 4), (4, 3), (5, 3)]


def test_wrong_order_captures_everything():
    got = run(solve_wrong_order, OURS)
    assert cells(got, "O") == [] and got == grid(*["XXXXXX"] * 6)


# ---------- the cost numbers the cards quote ----------
def walled(n):
    """An n by n board: a border of X around one huge O region."""
    return [["X" if r in (0, n - 1) or c in (0, n - 1) else "O" for c in range(n)] for r in range(n)]


def brute_visits(board):
    return sum(len(search(board, r, c)[1]) for r, c in cells(board, "O"))


def test_cost_numbers():
    for n in (3, 5, 8, 12):
        k = (n - 2) ** 2
        assert brute_visits(walled(n)) == k * k
    k = 198 ** 2
    assert k == 39_204 and k * k == 1_536_953_616  # about one and a half billion
    # the edge flood: each cell marked at most once, plus one visit each in the last pass
    assert 2 * 200 * 200 == 80_000
    for n in (3, 8, 40):
        every = [["O"] * n for _ in range(n)]
        assert len(mark_order(every)) == n * n


# ---------- edge cases ----------
def test_single_cell():
    for f in RUNGS:
        assert run(f, grid("O")) == grid("O")
        assert run(f, grid("X")) == grid("X")


def test_single_row_and_column():
    for f in RUNGS:
        assert run(f, grid("OXOOXO")) == grid("OXOOXO")
        assert run(f, grid("O", "X", "O")) == grid("O", "X", "O")


def test_all_one_letter():
    for f in RUNGS:
        assert run(f, grid(*["OOOO"] * 4)) == grid(*["OOOO"] * 4)
        assert run(f, grid(*["XXXX"] * 4)) == grid(*["XXXX"] * 4)


def snake(n, open_end):
    """One winding O region inside an X border; open_end adds one edge cell."""
    b = [["X"] * n for _ in range(n)]
    cols = range(1, n - 1)
    for i, r in enumerate(range(1, n - 1, 2)):
        for c in cols:
            b[r][c] = "O"
        if r + 2 < n - 1:
            b[r + 1][n - 2 if i % 2 == 0 else 1] = "O"
    if open_end:
        b[1][0] = "O"
    return b


def test_big_winding_region_needs_no_recursion():
    n = 200
    shut, opened = snake(n, False), snake(n, True)
    assert len(cells(shut, "O")) > sys.getrecursionlimit() * 10
    for f in (solve_by_region, solve):
        assert cells(run(f, shut), "O") == []
        assert run(f, opened) == opened


# ---------- random: every rung against the reference ----------
def test_random_small():
    rnd = random.Random(130)
    for _ in range(3000):
        m, n = rnd.randint(1, 7), rnd.randint(1, 7)
        p = rnd.choice([0.3, 0.5, 0.7, 0.9])
        board = [["O" if rnd.random() < p else "X" for _ in range(n)] for _ in range(m)]
        want = reference(board)
        for f in RUNGS:
            assert run(f, board) == want, (f.__name__, board)


def test_random_medium():
    rnd = random.Random(31)
    for _ in range(100):
        m, n = rnd.randint(8, 16), rnd.randint(8, 16)
        board = [["O" if rnd.random() < 0.65 else "X" for _ in range(n)] for _ in range(m)]
        want = reference(board)
        for f in RUNGS:
            assert run(f, board) == want

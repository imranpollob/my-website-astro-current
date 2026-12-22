import copy
import random
import sys
from collections import deque

import pytest

sys.dont_write_bytecode = True
from solution import (DIRS, extra_minute_bug, in_place_bug, is_fresh, line_cost, minute_by_minute,  # noqa: E402
                      oranges_rotting, reread_cost, rot_minutes, setup, snake, walk_trace)

RUNGS = [minute_by_minute, oranges_rotting]


def distances_from(grid, start):
    """Steps from one rotten orange to every orange it can reach (one start at a time)."""
    dist = {start: 0}
    todo = deque([start])
    while todo:
        r, c = todo.popleft()
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                todo.append((nr, nc))
    return dist


def reference(grid):
    """An independent answer (not a rung, only a check): each fresh orange rots at its distance to the
    nearest rotten orange, measured one rotten orange at a time."""
    cells = [(r, c) for r in range(len(grid)) for c in range(len(grid[0]))]
    per_start = [distances_from(grid, s) for s in cells if grid[s[0]][s[1]] == 2]
    worst = 0
    for r, c in cells:
        if grid[r][c] == 1:
            reach = [d[(r, c)] for d in per_start if (r, c) in d]
            if not reach:
                return -1
            worst = max(worst, min(reach))
    return worst


# ---------- the official LeetCode examples ----------
OFFICIAL = [
    ([[2, 1, 1], [1, 1, 0], [0, 1, 1]], 4),
    ([[2, 1, 1], [0, 1, 1], [1, 0, 1]], -1),
    ([[0, 2]], 0),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid,expected", OFFICIAL)
def test_official(rung, grid, expected):
    assert rung(grid) == expected


# ---------- our examples, the ones the short uses ----------
EXAMPLE = [[2, 1, 1, 1, 0, 1],
           [1, 0, 0, 1, 1, 1],
           [1, 1, 0, 1, 0, 1],
           [0, 1, 1, 1, 1, 2]]
CUT_OFF = [[2, 1, 0],
           [1, 1, 0],
           [0, 0, 1]]
ROW = [[2, 1, 1, 1, 1]]


@pytest.mark.parametrize("rung", RUNGS)
def test_examples(rung):
    assert rung(EXAMPLE) == 4
    assert rung(CUT_OFF) == -1
    assert rung(ROW) == 4


# ---------- edge cases ----------
EDGES = [
    ([[0]], 0),                          # nothing at all
    ([[1]], -1),                         # one fresh orange, nothing to rot it
    ([[2]], 0),                          # one rotten orange, nothing fresh
    ([[0, 0], [0, 0]], 0),
    ([[1, 1], [1, 1]], -1),              # fresh but no rotten
    ([[2, 2], [2, 2]], 0),
    ([[2, 0, 1]], -1),                   # an empty cell blocks the only way
    ([[2, 0], [0, 1]], -1),              # a corner touch is not a link
    ([[2], [1], [1]], 2),                # one column
    ([[2, 1, 1, 1, 2]], 2),              # two starts meet in the middle
    ([[1, 1, 2, 1, 1]], 2),
    ([[0, 1], [0, 0]], -1),
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid,expected", EDGES)
def test_edges(rung, grid, expected):
    assert rung(grid) == expected


@pytest.mark.parametrize("rung", RUNGS + [in_place_bug, extra_minute_bug])
def test_input_is_not_changed(rung):
    g = copy.deepcopy(EXAMPLE)
    rung(g)
    assert g == EXAMPLE


# ---------- random cases against the independent answer ----------
def test_random_all_rungs_agree():
    rng = random.Random(994)
    seen = set()
    for _ in range(4000):
        rows, cols = rng.randint(1, 10), rng.randint(1, 10)
        weights = rng.choice([(2, 6, 1), (1, 8, 1), (3, 5, 2), (1, 1, 1), (0, 20, 1), (5, 4, 1)])
        g = [rng.choices([0, 1, 2], weights=weights, k=cols) for _ in range(rows)]
        want = reference(g)
        seen.add(min(want, 2))
        assert minute_by_minute(g) == want, g
        assert oranges_rotting(g) == want, g
    assert seen == {-1, 0, 1, 2}


# ---------- the exact traces the walks show ----------
def test_setup_on_the_example():
    queue, fresh = setup(EXAMPLE)
    assert list(queue) == [(0, 0), (3, 5)] and fresh == 16


def test_walk_trace_on_the_example():
    steps = walk_trace(EXAMPLE)
    assert [len(s[0]) for s in steps] == [2, 4, 4, 6]       # taken from the line
    assert [len(s[1]) for s in steps] == [4, 4, 6, 2]       # rot in that minute
    assert [s[3] for s in steps] == [12, 8, 2, 0]           # fresh left
    assert set(steps[0][1]) == {(1, 0), (0, 1), (2, 5), (3, 4)}
    assert set(steps[1][1]) == {(2, 0), (0, 2), (1, 5), (3, 3)}
    assert set(steps[2][1]) == {(2, 1), (0, 3), (0, 5), (1, 4), (3, 2), (2, 3)}
    assert set(steps[3][1]) == {(3, 1), (1, 3)}
    assert len(steps[3][2]) == 2                            # the last two wait, and are never taken


def test_rot_minutes_are_distances_to_the_nearest_start():
    near = distances_from(EXAMPLE, (0, 0))
    far = distances_from(EXAMPLE, (3, 5))
    minutes = rot_minutes(EXAMPLE)
    assert all(minutes[cell] == min(near[cell], far[cell]) for cell in minutes)
    assert near[(0, 2)] == 2 and far[(0, 2)] == 6 and minutes[(0, 2)] == 2
    assert max(minutes.values()) == 4


def test_playing_the_clock_takes_five_passes_on_the_example():
    assert reread_cost(EXAMPLE)[0] == 5                    # four that turn oranges, one that finds nothing


def test_the_starting_oranges_are_spent_after_minute_one():
    after = [row[:] for row in EXAMPLE]
    for r, c in walk_trace(EXAMPLE)[0][1]:
        after[r][c] = 2
    assert sum(row.count(2) for row in after) == 6
    for r, c in ((0, 0), (3, 5)):
        assert not any(is_fresh(after, r + dr, c + dc) for dr, dc in DIRS)


# ---------- the claims about the two bugs ----------
def test_in_place_bug_races_down_a_row():
    assert in_place_bug(ROW) == 1
    assert oranges_rotting(ROW) == 4


def test_extra_minute_bug():
    assert extra_minute_bug(EXAMPLE) == 5
    assert extra_minute_bug([[0, 2]]) == 1
    assert extra_minute_bug(CUT_OFF) == -1


# ---------- the cost claims: a winding trail on the largest grid ----------
def test_costs_on_the_winding_trail():
    g = snake(10)
    assert sum(v != 0 for row in g for v in row) == 55
    assert oranges_rotting(g) == minute_by_minute(g) == 54
    passes, reads, checked = reread_cost(g)
    assert passes == 55 and reads == 5500
    assert checked[(0, 0)] == 55
    assert line_cost(g) == 100 + 54 * 4 == 316


def test_every_orange_leaves_the_line_at_most_once():
    rng = random.Random(5)
    for _ in range(500):
        g = [rng.choices([0, 1, 2], weights=(1, 6, 1), k=10) for _ in range(10)]
        taken = [cell for step in walk_trace(g) for cell in step[0]]
        assert len(taken) == len(set(taken))
        assert line_cost(g) <= 100 + 100 * 4

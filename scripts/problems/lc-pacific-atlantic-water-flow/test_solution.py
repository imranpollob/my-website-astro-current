import random
import sys

import pytest

from solution import (climb, climb_order, climb_strict, edge_seeds, near, pacific_atlantic,
                      pacific_atlantic_brute, pacific_atlantic_strict, reaches)

RUNGS = [pacific_atlantic_brute, pacific_atlantic]

OURS = [[4, 6, 6, 1, 4], [3, 6, 4, 7, 8], [8, 1, 8, 8, 9], [3, 9, 4, 3, 2], [9, 3, 5, 8, 5]]
OURS_ANSWER = [[0, 4], [1, 4], [2, 2], [2, 3], [2, 4], [3, 1], [4, 0]]


def slow_reference(h):
    """Independent check: relax 'can reach the ocean' until nothing changes (no search at all)."""
    m, n = len(h), len(h[0])
    pac = [[r == 0 or c == 0 for c in range(n)] for r in range(m)]
    atl = [[r == m - 1 or c == n - 1 for c in range(n)] for r in range(m)]
    for ok in (pac, atl):
        changed = True
        while changed:
            changed = False
            for r in range(m):
                for c in range(n):
                    if ok[r][c]:
                        continue
                    if any(ok[a][b] and h[a][b] <= h[r][c] for a, b in near(h, r, c)):
                        ok[r][c] = True
                        changed = True
    return [[r, c] for r in range(m) for c in range(n) if pac[r][c] and atl[r][c]]


# ---------- official examples ----------
OFFICIAL = [
    ([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]],
     [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]]),
    ([[1]], [[0, 0]]),
]


@pytest.mark.parametrize("h, want", OFFICIAL)
def test_official(h, want):
    for f in RUNGS:
        assert sorted(f(h)) == want, f.__name__
    assert slow_reference(h) == want


# ---------- our example ----------
def test_our_example():
    for f in RUNGS:
        assert f(OURS) == OURS_ANSWER, f.__name__
    assert slow_reference(OURS) == OURS_ANSWER


def test_cover_and_problem_cards():
    # the corner touching two oceans, and the cells the figures call out
    assert [0, 4] in OURS_ANSWER and [4, 0] in OURS_ANSWER
    pac, atl, size = reaches(OURS, 2, 2)  # the start cell of the obvious-way card
    assert pac and atl and size == 9
    assert reaches(OURS, 2, 3)[2] == 9  # its neighbour re-walks the same low cells
    assert reaches(OURS, 2, 4)[2] == 12
    assert reaches(OURS, 2, 1) == (False, False, 1)  # the low pit: water goes nowhere


def test_plateau_counts():
    # (2,2) and (2,3) are both 8: water goes either way across flat ground
    assert OURS[2][2] == OURS[2][3] == 8
    assert [2, 2] in OURS_ANSWER


def test_strict_bug_loses_flat_ground():
    got = pacific_atlantic_strict(OURS)
    assert [2, 2] not in got
    assert got == [p for p in OURS_ANSWER if p != [2, 2]]


def test_pacific_atlantic_floods_trace():
    pac, atl = edge_seeds(OURS)
    p_order = [p for p, _ in climb_order(OURS, pac)]
    a_order = [p for p, _ in climb_order(OURS, atl)]
    assert len(p_order) == len(set(p_order)) == 16
    assert len(a_order) == len(set(a_order)) == 14
    assert set(p_order) == climb(OURS, pac)
    assert set(a_order) == climb(OURS, atl)
    assert p_order[:9] == [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 0), (2, 0), (3, 0), (4, 0)]
    assert p_order[9:] == [(1, 1), (1, 3), (1, 4), (3, 1), (2, 3), (2, 4), (2, 2)]
    assert a_order[9:] == [(3, 1), (3, 3), (2, 3), (3, 2), (2, 2)]
    assert sorted(set(p_order) & set(a_order)) == [(r, c) for r, c in OURS_ANSWER]


def test_cost_numbers():
    # 200 x 200: forty thousand cells, a search from each can see them all
    cells = 200 * 200
    assert cells == 40000 and cells * cells == 1_600_000_000
    assert 2 * cells == 80000
    # worst case for the brute force: a flat grid, every search sees every cell
    flat = [[1] * 6 for _ in range(6)]
    assert reaches(flat, 3, 3)[2] == 36


# ---------- edge cases ----------
def test_single_cell():
    for f in RUNGS:
        assert f([[7]]) == [[0, 0]]


def test_single_row_and_column():
    # a row touches the Pacific on top and the Atlantic below: every cell counts
    for f in RUNGS:
        assert f([[3, 1, 4, 1, 5]]) == [[0, c] for c in range(5)]
        assert f([[3], [1], [4]]) == [[r, 0] for r in range(3)]


def test_flat_grid_everything_counts():
    for f in RUNGS:
        assert len(f([[5] * 4 for _ in range(4)])) == 16


def test_zero_heights():
    for f in RUNGS:
        assert f([[0, 0], [0, 0]]) == [[0, 0], [0, 1], [1, 0], [1, 1]]


def test_mountain_in_the_middle():
    h = [[1, 1, 1], [1, 9, 1], [1, 1, 1]]
    for f in RUNGS:
        assert [1, 1] in f(h)


def test_bowl_nothing_in_the_middle():
    h = [[9, 9, 9], [9, 1, 9], [9, 9, 9]]
    for f in RUNGS:
        assert [1, 1] not in f(h)


def test_big_grid_no_deep_calls():
    # 200 x 200 flat grid: the queue-based flood needs no recursion
    h = [[3] * 200 for _ in range(200)]
    assert len(pacific_atlantic(h)) == 40000
    # a long staircase snake: one flood has to walk a long path
    n = 200
    snake = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            snake[r][c] = r * n + (c if r % 2 == 0 else n - 1 - c)
    assert sys.getrecursionlimit() < 40000
    assert len(pacific_atlantic(snake)) >= 1


def test_does_not_change_input():
    h = [row[:] for row in OURS]
    pacific_atlantic(h)
    pacific_atlantic_brute(h)
    assert h == OURS


# ---------- random: every rung against the independent reference ----------
def test_random_small():
    rnd = random.Random(417)
    for _ in range(2000):
        m, n = rnd.randint(1, 6), rnd.randint(1, 6)
        top = rnd.choice([1, 2, 3, 9, 100000])
        h = [[rnd.randint(0, top) for _ in range(n)] for _ in range(m)]
        want = slow_reference(h)
        assert pacific_atlantic_brute(h) == want, h
        assert pacific_atlantic(h) == want, h
        assert set(map(tuple, pacific_atlantic_strict(h))) <= set(map(tuple, want))


def test_random_medium():
    rnd = random.Random(99)
    for _ in range(100):
        m, n = rnd.randint(7, 14), rnd.randint(7, 14)
        h = [[rnd.randint(0, rnd.choice([3, 20])) for _ in range(n)] for _ in range(m)]
        assert pacific_atlantic(h) == pacific_atlantic_brute(h) == slow_reference(h)


def test_reach_order_trace():
    from solution import reach_order
    seen, touches = reach_order(OURS, 2, 2)
    assert len(seen) == len(set(seen)) == 9 and seen[0] == (2, 2)
    assert {t for _, t in touches} == {"P", "A"}
    assert seen == [(2, 2), (3, 2), (1, 2), (2, 3), (2, 1), (3, 3), (1, 3), (0, 3), (3, 4)]
    assert touches == [((0, 3), "P"), ((3, 4), "A")]
    # its flat neighbour sees exactly the same nine cells
    assert set(reach_order(OURS, 2, 3)[0]) == set(seen)


def test_ring_sizes():
    pac, atl = edge_seeds(OURS)
    for seeds, want in ((pac, [9, 4, 2, 1]), (atl, [9, 2, 2, 1])):
        rings = [d for _, d in climb_order(OURS, seeds)]
        assert [rings.count(k) for k in range(4)] == want
    # the "last cell" of both walks is the middle eight, a flat step from the other eight
    assert climb_order(OURS, pac)[-1] == ((2, 2), 3)
    assert climb_order(OURS, atl)[-1] == ((2, 2), 3)
    assert OURS[2][3] == OURS[2][2] == 8


def test_coast_cell_five():
    # card "Which neighbours could pour into a coast cell": (4,2) holds a five on the bottom edge
    assert OURS[4][2] == 5
    feeds = [(a, b) for a, b in near(OURS, 4, 2) if OURS[a][b] >= 5]
    blocks = [(a, b) for a, b in near(OURS, 4, 2) if OURS[a][b] < 5]
    assert sorted(feeds) == [(4, 3)] and OURS[4][3] == 8
    assert sorted(blocks) == [(3, 2), (4, 1)] and OURS[3][2] == 4 and OURS[4][1] == 3


def test_pit_and_corners():
    assert all(OURS[a][b] > OURS[2][1] for a, b in near(OURS, 2, 1))  # nothing lower to flow to
    assert [0, 4] in OURS_ANSWER and [4, 0] in OURS_ANSWER  # the two corners that touch both oceans
    assert [0, 0] not in OURS_ANSWER and [4, 4] not in OURS_ANSWER

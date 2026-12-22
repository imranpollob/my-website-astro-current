import random

import pytest

from solution import (
    GATE, INF, WALL, fill_from_gates, fill_from_rooms, fill_one_gate_at_a_time_bug, fill_rooms,
    gate_floods, is_room, nearest_gate, rings_from_all_gates, search_rings,
)

RUNGS = [fill_from_rooms, fill_from_gates, fill_rooms]
I, W, G = INF, WALL, GATE

# the floor plan the short walks through
PLAN = [
    [G, I, I, W, I],
    [I, W, I, I, W],
    [I, W, I, I, I],
    [I, I, I, W, G],
]
ANSWER = [
    [0, 1, 2, W, I],
    [1, W, 3, 3, W],
    [2, W, 3, 2, 1],
    [3, 4, 4, W, 0],
]


def copy(grid):
    return [row[:] for row in grid]


def run(rung, grid):
    work = copy(grid)
    assert rung(work) is None
    return work


def reference(grid):
    """Relax until nothing changes: an independent brute force straight from the definition."""
    d = copy(grid)
    changed = True
    while changed:
        changed = False
        for r in range(len(d)):
            for c in range(len(d[0])):
                if d[r][c] in (W, G):
                    continue
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < len(d) and 0 <= nc < len(d[0]) and d[nr][nc] != W:
                        if d[nr][nc] != I and d[nr][nc] + 1 < d[r][c]:
                            d[r][c] = d[nr][nc] + 1
                            changed = True
    return d


# the two examples on the problem page (NeetCode's free copy, "Islands and Treasure")
OFFICIAL = [
    (
        [[I, W, G, I], [I, I, I, W], [I, W, I, W], [G, W, I, I]],
        [[3, W, 0, 1], [2, 2, 1, W], [1, W, 2, W], [0, W, 3, 4]],
    ),
    ([[G, W], [I, I]], [[0, W], [1, 2]]),
]

EDGES = [
    ([[I]], [[I]]),                              # one room, no gate
    ([[G]], [[G]]),
    ([[W]], [[W]]),
    ([[I, I], [I, I]], [[I, I], [I, I]]),        # no gates at all
    ([[G, G]], [[G, G]]),                        # no rooms
    ([[G, W, I]], [[G, W, I]]),                  # a sealed room keeps INF
    ([[G, I, I, I, G]], [[0, 1, 2, 1, 0]]),      # two gates meet in the middle
    ([[G], [I], [I]], [[0], [1], [2]]),          # one column
    ([[G, G, I]], [[0, 0, 1]]),                  # a gate walled in by a gate
]


@pytest.mark.parametrize("rung", RUNGS)
@pytest.mark.parametrize("grid, want", OFFICIAL + EDGES + [(PLAN, ANSWER)])
def test_fixed_cases(rung, grid, want):
    assert run(rung, grid) == want
    assert reference(grid) == want


def test_random_against_brute_force():
    rng = random.Random(286)
    for _ in range(3000):
        rows, cols = rng.randint(1, 8), rng.randint(1, 8)
        p_wall, p_gate = rng.random() * 0.5, rng.random() * 0.4
        grid = [[W if rng.random() < p_wall else G if rng.random() < p_gate else I for _ in range(cols)]
                for _ in range(rows)]
        want = reference(grid)
        for rung in RUNGS:
            assert run(rung, grid) == want, (rung.__name__, grid)


def test_full_size_grid():
    n = 100
    grid = [[I] * n for _ in range(n)]
    grid[0][0] = G
    got = run(fill_rooms, grid)
    assert got == [[r + c for c in range(n)] for r in range(n)]
    assert max(map(max, got)) == 198


# ---------- the traces the figures show ----------
def test_counts_of_the_plan():
    assert sum(row.count(I) for row in PLAN) == 13
    assert sum(row.count(G) for row in PLAN) == 2
    assert sum(row.count(W) for row in PLAN) == 5


def test_room_that_looks_close():
    # two squares from the lower gate in a straight line, four steps on foot, five from the other gate
    assert abs(3 - 3) + abs(2 - 4) == 2 and PLAN[3][3] == W
    assert nearest_gate(PLAN, 3, 2) == 4
    lower_closed = copy(PLAN)
    lower_closed[3][4] = W
    assert nearest_gate(lower_closed, 3, 2) == 5


def test_search_from_one_room():
    rings = search_rings(PLAN, 1, 2)
    assert [sorted(r) for r in rings] == [
        [(1, 2)],
        [(0, 2), (1, 3), (2, 2)],
        [(0, 1), (2, 3), (3, 2)],
        [(0, 0), (2, 4), (3, 1)],
    ]
    assert nearest_gate(PLAN, 1, 2) == 3


def test_work_on_the_plan():
    by_room, by_gate = [], []
    fill_from_rooms(copy(PLAN), by_room)
    fill_from_gates(copy(PLAN), by_gate)
    assert len(by_room) == 53
    assert len(by_gate) == 28               # 14 cells for each of the 2 gates
    assert (0, 0) not in by_room and (3, 4) not in by_room


def test_two_floods():
    first, second = gate_floods(PLAN)
    assert first == [
        [0, 1, 2, W, I],
        [1, W, 3, 4, W],
        [2, W, 4, 5, 6],
        [3, 4, 5, W, 0],
    ]
    assert second == ANSWER
    lowered = [(r, c) for r in range(4) for c in range(5) if second[r][c] != first[r][c]]
    assert lowered == [(1, 3), (2, 2), (2, 3), (2, 4), (3, 2)]


def test_rings():
    assert rings_from_all_gates(PLAN) == [
        [(0, 0), (3, 4)],
        [(1, 0), (0, 1), (2, 4)],
        [(2, 0), (0, 2), (2, 3)],
        [(3, 0), (1, 2), (1, 3), (2, 2)],
        [(3, 1), (3, 2)],
    ]


def test_is_room():
    assert is_room(PLAN, 0, 1)
    assert not any(is_room(PLAN, r, c) for r, c in ((0, 0), (0, 3), (-1, 0), (0, -1), (4, 0), (0, 5)))


def test_one_gate_at_a_time_bug():
    got = run(fill_one_gate_at_a_time_bug, PLAN)
    assert got[2][4] == 6 and ANSWER[2][4] == 1
    assert got == gate_floods(PLAN)[0]      # the second gate changes nothing


# ---------- the worst cases on the cost cards ----------
def visits(rung, grid):
    log = []
    rung(copy(grid), log)
    return len(log)


@pytest.mark.parametrize("n", [4, 10, 16])
def test_rung_one_worst_case_has_no_gate(n):
    assert visits(fill_from_rooms, [[I] * n for _ in range(n)]) == (n * n) ** 2


@pytest.mark.parametrize("n", [4, 10, 16])
def test_rung_two_with_half_gates(n):
    grid = [[G] * n if r < n // 2 else [I] * n for r in range(n)]
    assert visits(fill_from_gates, grid) == (n * n // 2) * (n * n)


def test_cost_card_numbers():
    cells = 100 * 100
    assert cells * cells == 100_000_000
    assert (cells // 2) * cells == 50_000_000
    assert cells * 4 == 40_000

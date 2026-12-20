import random
from island import (count_islands, count_islands_bfs, flood, flood_bfs, dfs_order,
                    bfs_rings, scan_trace, local_rule_starts)

GRID = [
    [1, 1, 0, 0, 0, 1],
    [1, 1, 1, 0, 1, 1],
    [0, 0, 1, 0, 0, 0],
    [1, 0, 0, 1, 1, 0],
    [1, 1, 0, 0, 1, 0],
]
BLOCK = [[1] * 4 for _ in range(4)]


def copy(g):
    return [row[:] for row in g]


def brute_count(grid):
    """Label propagation: every land cell takes the smallest label among its land neighbours
    until nothing changes. Then count the distinct labels. No search, no marks."""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    label = {(r, c): r * cols + c for r in range(rows) for c in range(cols) if grid[r][c] == 1}
    changed = True
    while changed:
        changed = False
        for (r, c), v in list(label.items()):
            best = min([v] + [label[n] for n in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if n in label])
            if best < v:
                label[(r, c)] = best
                changed = True
    return len(set(label.values()))


def test_example():
    assert count_islands(copy(GRID)) == 4
    assert count_islands_bfs(copy(GRID)) == 4


def test_marks_everything():
    g = copy(GRID)
    count_islands(g)
    assert all(v in (0, 2) for row in g for v in row)
    assert sum(v == 2 for row in g for v in row) == 15


def test_edges():
    for f in (count_islands, count_islands_bfs):
        assert f([]) == 0
        assert f([[]]) == 0
        assert f([[0]]) == 0
        assert f([[1]]) == 1
        assert f([[0, 0], [0, 0]]) == 0
        assert f([[1, 1], [1, 1]]) == 1
        assert f([[1, 0, 1, 1, 0, 1]]) == 3
        assert f([[1], [0], [1], [1]]) == 2
        assert f([[1, 0], [0, 1]]) == 2          # a corner touch is not a link
        assert f([[0, 1], [1, 0]]) == 2


def test_random_against_brute():
    rng = random.Random(7)
    for _ in range(3000):
        rows, cols = rng.randint(1, 8), rng.randint(1, 8)
        p = rng.random()
        grid = [[1 if rng.random() < p else 0 for _ in range(cols)] for _ in range(rows)]
        exp = brute_count(grid)
        assert count_islands(copy(grid)) == exp
        assert count_islands_bfs(copy(grid)) == exp


def test_flood_marks_one_island():
    g = copy(GRID)
    flood(g, 0, 5)
    assert [(r, c) for r in range(5) for c in range(6) if g[r][c] == 2] == [(0, 5), (1, 4), (1, 5)]
    g = copy(GRID)
    flood_bfs(g, 3, 3)
    assert [(r, c) for r in range(5) for c in range(6) if g[r][c] == 2] == [(3, 3), (3, 4), (4, 4)]


# ---------- The exact traces the figures animate ----------

def test_local_rule_trace():
    # The obvious-way card: five starts, one island counted twice.
    assert local_rule_starts(GRID) == [(0, 0), (0, 5), (1, 4), (3, 0), (3, 3)]


def test_dfs_trace_island_one():
    # The idea card: flood order of the top-left island.
    assert dfs_order(GRID, 0, 0) == [(0, 0), (1, 0), (1, 1), (0, 1), (1, 2), (2, 2)]


def test_scan_trace():
    islands, skipped = scan_trace(GRID)
    assert [start for start, _ in islands] == [(0, 0), (0, 5), (3, 0), (3, 3)]
    assert [order for _, order in islands] == [
        [(0, 0), (1, 0), (1, 1), (0, 1), (1, 2), (2, 2)],
        [(0, 5), (1, 5), (1, 4)],
        [(3, 0), (4, 0), (4, 1)],
        [(3, 3), (3, 4), (4, 4)],
    ]
    # land the scan passes after it was marked; (1, 4) is the second "start" of the bad rule
    assert (1, 4) in skipped


def test_block_traces():
    order = dfs_order(BLOCK, 0, 0)
    assert order == [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (2, 1), (1, 1), (0, 1),
                     (0, 2), (1, 2), (2, 2), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3)]
    border, ring = bfs_rings(BLOCK, 0, 0)
    assert all(ring[(r, c)] == r + c for r in range(4) for c in range(4))
    assert [ring[x] for x in border] == sorted(ring[x] for x in border)


def test_traces_match_real_flood():
    # the trace helpers mark exactly the cells the real functions mark
    rng = random.Random(3)
    for _ in range(500):
        grid = [[rng.randint(0, 1) for _ in range(6)] for _ in range(5)]
        land = [(r, c) for r in range(5) for c in range(6) if grid[r][c] == 1]
        if not land:
            continue
        r, c = rng.choice(land)
        g1, g2 = copy(grid), copy(grid)
        flood(g1, r, c)
        flood_bfs(g2, r, c)
        assert g1 == g2
        assert sorted(dfs_order(grid, r, c)) == sorted(x for x in land if g1[x[0]][x[1]] == 2)
        assert sorted(bfs_rings(grid, r, c)[0]) == sorted(dfs_order(grid, r, c))

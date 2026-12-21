import random
from solution import repeated, max_area, area_from


def test_official_examples():
    grid = [[0,0,1,0,0,0,0,1,0,0,0,0,0],[0,0,0,0,0,0,0,1,1,1,0,0,0],[0,1,1,0,1,0,0,0,0,0,0,0,0],[0,1,0,0,1,1,0,0,1,0,1,0,0],[0,1,0,0,1,1,0,0,1,1,1,0,0],[0,0,0,0,0,0,0,0,0,0,1,0,0],[0,0,0,0,0,0,0,1,1,1,0,0,0],[0,0,0,0,0,0,0,1,1,0,0,0,0]]
    for fn in (repeated, max_area):
        assert fn(grid) == 6
        assert fn([[0]*8]) == 0


def test_edges_and_marks():
    for fn in (repeated, max_area):
        assert fn([[1]]) == 1
        assert fn([[1, 0], [0, 1]]) == 1
        assert fn([[1]*50 for _ in range(50)]) == 2500
    seen = set()
    assert area_from([[1,1,0],[1,0,1]], (0,0), seen) == 3
    assert seen == {(0,0),(0,1),(1,0)}


def independent_area(grid):
    # Repeatedly merge intersecting sets of neighbouring land cells.
    groups = []
    rows, cols = len(grid), len(grid[0])
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]:
                groups.append({(r,c)})
    changed = True
    while changed:
        changed = False
        for i in range(len(groups)):
            if changed:
                break
            for j in range(i + 1, len(groups)):
                if any(abs(r-s) + abs(c-t) == 1 for r,c in groups[i] for s,t in groups[j]):
                    groups[i].update(groups.pop(j))
                    changed = True
                    break
    return max((len(g) for g in groups), default=0)


def test_random():
    rng = random.Random(695)
    for _ in range(1200):
        grid = [[rng.randrange(2) for _ in range(rng.randint(1, 6))]]
        grid += [[rng.randrange(2) for _ in grid[0]] for _ in range(rng.randint(0, 5))]
        assert max_area(grid) == repeated(grid) == independent_area(grid)


def test_short_walk():
    grid = [[1,1,0,0,1], [1,0,0,1,1], [0,0,0,1,0], [1,1,0,0,0]]
    seen = set()
    assert area_from(grid, (0, 0), seen) == 3
    assert seen == {(0,0), (0,1), (1,0)}
    assert area_from(grid, (0, 4), seen) == 4
    assert seen == {(0,0), (0,1), (1,0), (0,4), (1,4), (1,3), (2,3)}
    assert area_from(grid, (3, 0), seen) == 2
    assert max_area(grid) == repeated(grid) == 4



def test_animated_order():
    grid = [[1,1,0,0,1], [1,0,0,1,1], [0,0,0,1,0], [1,1,0,0,0]]
    for start, expected in [
        ((0,0), [(0,0), (0,1), (1,0)]),
        ((0,4), [(0,4), (1,4), (1,3), (2,3)]),
        ((1,3), [(1,3), (1,4), (0,4), (2,3)]),
    ]:
        trace = []
        assert area_from(grid, start, set(), trace) == len(expected)
        assert trace == expected

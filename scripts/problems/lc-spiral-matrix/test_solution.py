import random

from solution import (nonempty_sides, spiral_no_bottom_guard, spiral_no_left_guard, spiral_order, spiral_visited,
                      turns, visited_trace, walls_trace)

RUNGS = [spiral_visited, spiral_order]
OURS = [[4, 9, 2, 7], [8, 1, 6, 3], [5, 11, 10, 12]]


def brute(matrix):
    # straight from the idea: take the top row off, then turn what is left a quarter turn and repeat
    rows = [list(r) for r in matrix]
    out = []
    while rows:
        out += rows.pop(0)
        rows = [list(r) for r in zip(*rows)][::-1]
    return out


def check(matrix, want):
    assert brute(matrix) == want
    for f in RUNGS:
        assert f([list(r) for r in matrix]) == want, (f.__name__, matrix)


def test_official_examples():
    check([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [1, 2, 3, 6, 9, 8, 7, 4, 5])
    check([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]], [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7])


def test_our_examples():
    check(OURS, [4, 9, 2, 7, 3, 12, 10, 11, 5, 8, 1, 6])
    check([[3, 8, 1], [6, 2, 9], [5, 7, 4], [0, 10, 11]], [3, 8, 1, 9, 4, 11, 10, 0, 5, 6, 2, 7])


def test_edge_cases():
    check([[7]], [7])
    check([[5, 8, 2]], [5, 8, 2])            # one row
    check([[5], [8], [2]], [5, 8, 2])        # one column
    check([[1, 2], [3, 4]], [1, 2, 4, 3])
    check([[-100, 100], [0, -1]], [-100, 100, -1, 0])  # negatives are just values
    check([[1, 2, 3], [4, 5, 6], [7, 8, 9]][:1], [1, 2, 3])
    check([[1, 2], [3, 4], [5, 6]], [1, 2, 4, 6, 5, 3])
    check([[1, 2, 3, 4, 5]], [1, 2, 3, 4, 5])
    check([[1], [2]], [1, 2])


def test_every_number_once():
    for m in range(1, 11):
        for n in range(1, 11):
            g = [[r * n + c for c in range(n)] for r in range(m)]
            for f in RUNGS:
                assert sorted(f(g)) == list(range(m * n))


def test_visited_trace():
    ev = visited_trace(OURS)
    assert [(r, c) for r, c, *_ in ev] == [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (2, 2), (2, 1), (2, 0), (1, 0), (1, 1), (1, 2)]
    assert [(r, c) for r, c, _, t, _ in ev if t] == [(0, 3), (2, 3), (2, 0), (1, 0), (1, 2)]
    blocked = [b for *_, b in ev if b]
    # off the grid three times, then into a read cell twice
    assert blocked == [(0, 4), (3, 3), (2, -1), (0, 0), (1, 3)]
    assert turns(3, 4) == 5 and turns(10, 10) == 19


def test_walls_trace():
    t = walls_trace(OURS)
    assert [(s[0], len(s[1]), s[2]) for s in t] == [
        ("top", 4, (1, 2, 0, 3)), ("right", 2, (1, 2, 0, 2)), ("bottom", 3, (1, 1, 0, 2)), ("left", 1, (1, 1, 1, 2)),
        ("top", 2, (2, 1, 1, 2)), ("right", 0, (2, 1, 1, 1)), ("bottom-skipped", 0, (2, 1, 1, 1)), ("left", 0, (2, 1, 2, 1))]
    assert nonempty_sides(10, 10) == 19 and nonempty_sides(3, 4) == 5


def test_watch_out_bugs():
    assert spiral_no_bottom_guard([[5, 8, 2]]) == [5, 8, 2, 8, 5]
    assert spiral_no_left_guard([[5], [8], [2]]) == [5, 8, 2, 8]
    assert spiral_no_bottom_guard(OURS) == spiral_order(OURS) + [1]
    assert spiral_no_left_guard(OURS) == spiral_order(OURS)  # this grid ends on a row, so only the other guard shows
    # a grid that ends on a single column needs the left guard
    g = [[r * 3 + c for c in range(3)] for r in range(5)]
    assert spiral_no_left_guard(g) != spiral_order(g)


def test_random_against_brute():
    rng = random.Random(54)
    for _ in range(3000):
        m, n = rng.randint(1, 10), rng.randint(1, 10)
        g = [[rng.randint(-100, 100) for _ in range(n)] for _ in range(m)]
        want = brute(g)
        for f in RUNGS:
            assert f([list(r) for r in g]) == want, (f.__name__, g)

import copy
import random

from solution import (marks, set_zeroes, set_zeroes_as_you_go, set_zeroes_copy, set_zeroes_edges_early,
                      set_zeroes_no_flags, set_zeroes_notes, zeroed_by_notes)

RUNGS = [set_zeroes_copy, set_zeroes_notes, set_zeroes]

A = [[6, 2, 5, 3, 8], [4, 0, 7, 9, 1], [3, 8, 2, 5, 6], [9, 1, 4, 0, 7]]
A_OUT = [[6, 0, 5, 0, 8], [0, 0, 0, 0, 0], [3, 0, 2, 0, 6], [0, 0, 0, 0, 0]]
B = [[5, 0, 6, 2], [0, 4, 8, 3], [7, 1, 9, 5]]
B_OUT = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 9, 5]]


def brute(m):
    # straight from the statement: a cell becomes 0 if its row or its column holds a zero in the ORIGINAL grid
    rows, cols = len(m), len(m[0])
    zr = {r for r in range(rows) for c in range(cols) if m[r][c] == 0}
    zc = {c for r in range(rows) for c in range(cols) if m[r][c] == 0}
    return [[0 if (r in zr or c in zc) else m[r][c] for c in range(cols)] for r in range(rows)]


def check(m, want):
    assert brute(m) == want
    for f in RUNGS:
        g = copy.deepcopy(m)
        outer, rows = g, [id(r) for r in g]
        assert f(g) is None
        assert g is outer and [id(r) for r in g] == rows, f.__name__  # in place: same lists
        assert g == want, (f.__name__, m)


def test_official_examples():
    check([[1, 1, 1], [1, 0, 1], [1, 1, 1]], [[1, 0, 1], [0, 0, 0], [1, 0, 1]])
    check([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]], [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]])


def test_our_examples():
    check(A, A_OUT)
    check(B, B_OUT)


def test_edge_cases():
    check([[0]], [[0]])
    check([[7]], [[7]])
    check([[1, 0]], [[0, 0]])
    check([[1], [0], [2]], [[0], [0], [0]])
    check([[0, 1], [1, 1]], [[0, 0], [0, 1]])
    check([[1, 1], [1, 0]], [[1, 0], [0, 0]])
    check([[0, 0], [0, 0]], [[0, 0], [0, 0]])
    check([[-2**31, 2**31 - 1, 0], [5, -1, 3]], [[0, 0, 0], [5, -1, 0]])
    check([[3, 4, 5], [6, 7, 8]], [[3, 4, 5], [6, 7, 8]])  # no zero: nothing changes
    check([[0, 3, 4], [5, 6, 7], [8, 9, 1]], [[0, 0, 0], [0, 6, 7], [0, 9, 1]])  # corner zero
    check([[1, 2, 3], [4, 5, 6], [7, 0, 9]], [[1, 0, 3], [4, 0, 6], [0, 0, 0]])  # last row
    check([[1, 0, 3], [4, 5, 6], [7, 8, 9]], [[0, 0, 0], [4, 0, 6], [7, 0, 9]])  # first row only
    check([[1, 2, 3], [0, 5, 6], [7, 8, 9]], [[0, 2, 3], [0, 0, 0], [0, 8, 9]])  # first column only


def test_wrong_versions_are_wrong():
    # the three slips the short shows must really fail on the grids it shows
    g = copy.deepcopy(A); set_zeroes_as_you_go(g)
    assert g == [[6, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]  # the cascade
    assert g != A_OUT
    g = copy.deepcopy(B); set_zeroes_no_flags(g)
    assert g == [[5, 0, 6, 2], [0, 0, 0, 0], [7, 0, 9, 5]]  # first row and column left alone
    assert g != B_OUT
    g = copy.deepcopy(B); set_zeroes_edges_early(g)
    assert g == [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]  # the zeroed first row wipes every column
    assert g != B_OUT


def test_our_trace():
    # the walk marks (1,0) and (0,1) for the zero at (1,1), then (3,0) and (0,3) for the zero at (3,3)
    assert marks(A) == [(1, 0), (0, 1), (3, 0), (0, 3)]
    g = copy.deepcopy(A)
    for r, c in marks(A):
        g[r][c] = 0
    assert g == [[6, 0, 5, 0, 8], [0, 0, 7, 9, 1], [3, 8, 2, 5, 6], [0, 1, 4, 0, 7]]
    assert zeroed_by_notes(g) == [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 3), (3, 1), (3, 2), (3, 3), (3, 4)]
    for r, c in zeroed_by_notes(g):
        g[r][c] = 0
    assert g == A_OUT  # the first row and column need no flag here: their notes are already zeros


def test_flags_example():
    assert marks(B) == []  # no zero inside: the only zeros sit on the edges
    assert 0 in B[0] and any(row[0] == 0 for row in B)


def test_random_all_rungs_match_brute_force():
    rnd = random.Random(73)
    for _ in range(3000):
        rows, cols = rnd.randint(1, 7), rnd.randint(1, 7)
        p = rnd.choice([0.0, 0.05, 0.15, 0.3, 0.6])
        m = [[0 if rnd.random() < p else rnd.choice([-2**31, -5, -1, 1, 2, 9, 2**31 - 1]) for _ in range(cols)]
             for _ in range(rows)]
        want = brute(m)
        for f in RUNGS:
            g = copy.deepcopy(m)
            f(g)
            assert g == want, (f.__name__, m)


def test_random_slips_do_fail_sometimes():
    rnd = random.Random(5)
    seen = {set_zeroes_as_you_go: 0, set_zeroes_edges_early: 0, set_zeroes_no_flags: 0}
    for _ in range(2000):
        rows, cols = rnd.randint(1, 5), rnd.randint(1, 5)
        m = [[0 if rnd.random() < 0.2 else rnd.randint(1, 9) for _ in range(cols)] for _ in range(rows)]
        for f in seen:
            g = copy.deepcopy(m)
            f(g)
            seen[f] += g != brute(m)
    assert all(v > 0 for v in seen.values()), seen

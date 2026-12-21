import copy
import random

from solution import (flip_swaps, reverse_swaps, ring_moves, rotate, rotate_copy, rotate_double_swap,
                      rotate_mirror_first, rotate_ring, rotate_straight_write)

RUNGS = [rotate_copy, rotate, rotate_ring]

EXAMPLE = [[3, 8, 1], [6, 2, 9], [7, 5, 4]]
EXAMPLE_OUT = [[7, 6, 3], [5, 2, 8], [4, 9, 1]]


def brute(m):
    # from the statement: the cell at row r, column c goes to row c, column n - 1 - r
    n = len(m)
    out = [[None] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            out[c][n - 1 - r] = m[r][c]
    assert out == [list(row) for row in zip(*m[::-1])]  # the same turn, from the Python docs' zip
    return out


def check(m, want):
    assert brute(m) == want
    for f in RUNGS:
        g = copy.deepcopy(m)
        outer, rows = g, [id(r) for r in g]
        assert f(g) is None
        assert g is outer and [id(r) for r in g] == rows, f.__name__  # in place: same lists
        assert g == want, (f.__name__, m)


def test_official_examples():
    check([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[7, 4, 1], [8, 5, 2], [9, 6, 3]])
    check([[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]],
          [[15, 13, 2, 5], [14, 3, 4, 1], [12, 6, 8, 9], [16, 7, 10, 11]])


def test_our_example():
    check(EXAMPLE, EXAMPLE_OUT)


def test_edge_cases():
    check([[5]], [[5]])
    check([[1, 2], [3, 4]], [[3, 1], [4, 2]])
    check([[-1000, 1000], [0, -5]], [[0, -1000], [-5, 1000]])
    check([[7, 7], [7, 7]], [[7, 7], [7, 7]])
    check([[2, 2, 2], [2, 9, 2], [2, 2, 2]], [[2, 2, 2], [2, 9, 2], [2, 2, 2]])
    check([[1, 1, 0], [0, 1, 0], [0, 0, 0]], [[0, 0, 1], [0, 1, 1], [0, 0, 0]])


def test_four_turns_give_back_the_grid():
    for f in RUNGS:
        m = copy.deepcopy(EXAMPLE)
        for _ in range(4):
            f(m)
        assert m == EXAMPLE


def test_max_size():
    m = [[(r * 20 + c) % 2001 - 1000 for c in range(20)] for r in range(20)]
    check(m, brute(m))


def test_center_stays_for_odd_n():
    for n in (1, 3, 5, 7):
        m = [[r * n + c for c in range(n)] for r in range(n)]
        mid = m[n // 2][n // 2]
        rotate(m)
        assert m[n // 2][n // 2] == mid


def test_flip_trace():
    assert flip_swaps(3) == [((0, 1), (1, 0)), ((0, 2), (2, 0)), ((1, 2), (2, 1))]
    m = copy.deepcopy(EXAMPLE)
    steps = []
    for a, b in flip_swaps(3):
        m[a[0]][a[1]], m[b[0]][b[1]] = m[b[0]][b[1]], m[a[0]][a[1]]
        steps.append(copy.deepcopy(m))
    assert steps == [
        [[3, 6, 1], [8, 2, 9], [7, 5, 4]],
        [[3, 6, 7], [8, 2, 9], [1, 5, 4]],
        [[3, 6, 7], [8, 2, 5], [1, 9, 4]],
    ]


def test_reverse_trace():
    assert reverse_swaps(3) == [((0, 0), (0, 2)), ((1, 0), (1, 2)), ((2, 0), (2, 2))]
    m = [[3, 6, 7], [8, 2, 5], [1, 9, 4]]
    for a, b in reverse_swaps(3):
        m[a[0]][a[1]], m[b[0]][b[1]] = m[b[0]][b[1]], m[a[0]][a[1]]
    assert m == EXAMPLE_OUT


def test_where_one_cell_goes():
    # the 8 sits at row 0, column 1: the flip puts it at row 1, column 0, the row reversal at row 1, column 2
    m = [[3, 6, 7], [8, 2, 5], [1, 9, 4]]
    assert m[1][0] == 8 and EXAMPLE[0][1] == 8 and EXAMPLE_OUT[1][2] == 8


def test_ring_trace():
    assert ring_moves(3, 0, 0) == [("spare", (0, 0)), ((0, 0), (2, 0)), ((2, 0), (2, 2)), ((2, 2), (0, 2)), ((0, 2), "spare")]
    assert ring_moves(3, 0, 1) == [("spare", (0, 1)), ((0, 1), (1, 0)), ((1, 0), (2, 1)), ((2, 1), (1, 2)), ((1, 2), "spare")]
    m = copy.deepcopy(EXAMPLE)
    spare = None
    snaps = []
    for tgt, src in ring_moves(3, 0, 0):
        if tgt == "spare":
            spare = m[src[0]][src[1]]
        elif src == "spare":
            m[tgt[0]][tgt[1]] = spare
        else:
            m[tgt[0]][tgt[1]] = m[src[0]][src[1]]
        snaps.append(copy.deepcopy(m))
    assert snaps[-1] == [[7, 8, 3], [6, 2, 9], [4, 5, 1]]
    assert snaps[1] == [[7, 8, 1], [6, 2, 9], [7, 5, 4]]
    assert snaps[2] == [[7, 8, 1], [6, 2, 9], [4, 5, 4]]
    assert snaps[3] == [[7, 8, 1], [6, 2, 9], [4, 5, 1]]
    rotate_ring(m := copy.deepcopy(EXAMPLE))
    assert m == EXAMPLE_OUT


def test_straight_write_is_wrong():
    m = copy.deepcopy(EXAMPLE)
    rotate_straight_write(m)
    assert m != EXAMPLE_OUT
    assert m == [[7, 6, 3], [8, 2, 8], [3, 8, 3]]


def test_straight_write_first_overwrite():
    m = copy.deepcopy(EXAMPLE)
    m[0][2] = m[0][0]  # the first write: the 3 goes to its home, on top of the 1
    assert m[0] == [3, 8, 3] and 1 not in [v for row in m for v in row]


def test_double_swap_bug():
    m = copy.deepcopy(EXAMPLE)
    rotate_double_swap(m)
    assert m == [[1, 8, 3], [9, 2, 6], [4, 5, 7]]  # each row mirrored, not turned
    assert m != EXAMPLE_OUT


def test_mirror_first_bug():
    m = copy.deepcopy(EXAMPLE)
    rotate_mirror_first(m)
    assert m == [[1, 9, 4], [8, 2, 5], [3, 6, 7]]  # a quarter turn the other way
    assert m != EXAMPLE_OUT


def test_random_against_brute():
    rng = random.Random(48)
    for _ in range(2000):
        n = rng.randint(1, 20)
        hi = rng.choice([1, 3, 1000])
        m = [[rng.randint(-hi, hi) for _ in range(n)] for _ in range(n)]
        want = brute(m)
        for f in RUNGS:
            g = copy.deepcopy(m)
            f(g)
            assert g == want, (f.__name__, m)

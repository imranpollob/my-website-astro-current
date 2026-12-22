import random
from itertools import combinations

import pytest

from solution import (BAD, BOXES, COLS, FIRST, GOOD, ROWS, SECOND, STUCK, box_number, is_valid_sudoku,
                      read_count, to_board, valid_by_groups, valid_by_looking, walk, wrong_box_number)

RUNGS = [valid_by_looking, valid_by_groups, is_valid_sudoku]

LC1 = to_board(["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1",
                "7...2...6", ".6....28.", "...419..5", "....8..79"])
LC2 = [row[:] for row in LC1]
LC2[0][0] = "8"
EMPTY = to_board(["........."] * 9)


def oracle(board):
    """The definition itself: no two equal digits in cells that share a row, column or box."""
    filled = [(r, c) for r in range(9) for c in range(9) if board[r][c] != "."]
    for (a, b), (x, y) in combinations(filled, 2):
        if board[a][b] == board[x][y] and (a == x or b == y or (a // 3, b // 3) == (x // 3, y // 3)):
            return False
    return True


def solved(rng):
    shuffled = lambda s: rng.sample(list(s), len(s))
    rows = [g * 3 + r for g in shuffled(range(3)) for r in shuffled(range(3))]
    cols = [g * 3 + c for g in shuffled(range(3)) for c in shuffled(range(3))]
    nums = shuffled("123456789")
    return [[nums[(3 * (r % 3) + r // 3 + c) % 9] for c in cols] for r in rows]


def shared(p, q):
    out = []
    if p[0] == q[0]:
        out.append("row")
    if p[1] == q[1]:
        out.append("col")
    if box_number(*p) == box_number(*q):
        out.append("box")
    return out


@pytest.mark.parametrize("check", RUNGS)
def test_fixed_cases(check):
    assert check(LC1) is True
    assert check(LC2) is False
    assert check(GOOD) is True
    assert check(BAD) is False
    assert check(EMPTY) is True
    assert check(STUCK) is True
    assert check(solved(random.Random(1))) is True


@pytest.mark.parametrize("check", RUNGS)
@pytest.mark.parametrize("p,q,kind", [
    ((0, 0), (0, 8), ["row"]),
    ((0, 0), (8, 0), ["col"]),
    ((0, 0), (1, 1), ["box"]),
    ((8, 8), (6, 6), ["box"]),
])
def test_each_rule_alone(check, p, q, kind):
    assert shared(p, q) == kind
    board = [row[:] for row in EMPTY]
    board[p[0]][p[1]] = board[q[0]][q[1]] = "7"
    assert check(board) is False


@pytest.mark.parametrize("check", RUNGS)
def test_same_digit_in_no_shared_group_is_fine(check):
    board = [row[:] for row in EMPTY]
    board[0][0] = board[4][4] = board[8][8] = "7"
    assert check(board) is True


def test_random_boards_against_the_definition():
    rng = random.Random(36)
    seen = {True: 0, False: 0}
    box_only = 0
    for trial in range(6000):
        board = solved(rng)
        keep = rng.uniform(0.1, 1.0)
        board = [[v if rng.random() < keep else "." for v in row] for row in board]
        if trial % 3 == 1:          # plant one extra digit
            r, c = rng.randrange(9), rng.randrange(9)
            board[r][c] = rng.choice("123456789")
        elif trial % 3 == 2:        # plant a clash inside a box only
            r, c = rng.randrange(9), rng.randrange(9)
            y = rng.choice([v for v in range(r // 3 * 3, r // 3 * 3 + 3) if v != r])
            x = rng.choice([v for v in range(c // 3 * 3, c // 3 * 3 + 3) if v != c])
            board[y][x] = board[r][c] = rng.choice("123456789")
        want = oracle(board)
        seen[want] += 1
        clashes = [shared(p, q) for p, q in combinations(
            [(r, c) for r in range(9) for c in range(9) if board[r][c] != "."], 2)
            if board[p[0]][p[1]] == board[q[0]][q[1]] and shared(p, q)]
        box_only += bool(clashes) and all(k == ["box"] for k in clashes)
        for check in RUNGS:
            assert check(board) is want, (check.__name__, board)
        assert (not walk(board) or not walk(board)[-1]["hits"]) is want
    assert min(seen.values()) > 1800, seen
    assert box_only > 300, box_only


def test_the_example_boards():
    assert sum(v != "." for row in GOOD for v in row) == 32
    assert [sum(v != "." for v in row) for row in GOOD] == [4, 2, 2, 5, 5, 3, 5, 4, 2]
    assert GOOD[SECOND[0]][SECOND[1]] == "." and BAD[FIRST[0]][FIRST[1]] == BAD[SECOND[0]][SECOND[1]] == "3"
    assert shared(FIRST, SECOND) == ["box"] and box_number(*FIRST) == 4
    threes = [(r, c) for r in range(9) for c in range(9) if BAD[r][c] == "3"]
    assert [p for p in combinations(threes, 2) if shared(*p)] == [(FIRST, SECOND)]


def test_a_check_without_boxes_misses_the_bad_board():
    """So the example on the cards really needs the box rule."""
    for group in ROWS + COLS:
        digits = [BAD[r][c] for r, c in group if BAD[r][c] != "."]
        assert len(digits) == len(set(digits))


def test_the_walk_on_the_cards():
    steps = walk(BAD)
    short = [(s["r"], s["c"], s["d"]) for s in steps]
    assert short[:6] == [(0, 0, "1"), (0, 2, "4"), (0, 3, "2"), (0, 6, "9"), (1, 2, "9"), (1, 3, "1")]
    assert len(steps) == 20 and short[-1] == (5, 3, "3") and short[-2] == (5, 2, "6")
    assert steps[-1]["hits"] == ("box",) and steps[-1]["cell"] == 49 and steps[-1]["b"] == 4
    assert steps[-1]["before"] == (["6"], ["2", "1", "9"], ["5", "3", "9"])
    assert steps[4]["hits"] == () and steps[4]["before"] == ([], ["4"], ["1", "4"])
    assert steps[5]["before"] == (["9"], ["2"], ["2"])
    assert all(not s["hits"] for s in steps[:-1])


def test_where_the_obvious_way_stops():
    """The look around card: the digits it passes, then the first one that has a twin."""
    filled = [(r, c) for r in range(9) for c in range(9) if BAD[r][c] != "."]
    first = next(p for p in filled if any(BAD[y][x] == BAD[p[0]][p[1]] for y, x in peers(*p)))
    assert first == FIRST and filled.index(first) == 10
    assert filled[:11] == [(0, 0), (0, 2), (0, 3), (0, 6), (1, 2), (1, 3), (2, 1), (2, 2), (3, 0), (3, 4), (3, 5)]
    assert [(s["r"], s["c"]) for s in walk(BAD)[:11]] == filled[:11]
    ok, reads = read_count(valid_by_looking, BAD)
    # 31 cells up to (3, 5), ten digits pass with 24 looks each, the eleventh stops inside its box
    assert ok is False and 31 + 10 * 24 < reads <= 33 + 11 * 24


def peers(r, c):
    return {(y, x) for y in range(9) for x in range(9) if (y, x) != (r, c) and shared((r, c), (y, x))}


def test_numbers_on_the_cards():
    assert all(len(peers(r, c)) == 20 for r in range(9) for c in range(9))
    full = solved(random.Random(5))
    assert read_count(valid_by_looking, full) == (True, 2025) and 2025 == 81 + 81 * 24
    assert read_count(valid_by_groups, full) == (True, 243)
    assert read_count(is_valid_sudoku, full) == (True, 81)
    assert read_count(valid_by_looking, GOOD) == (True, 81 + 32 * 24)
    assert read_count(valid_by_groups, GOOD) == (True, 243)
    assert read_count(is_valid_sudoku, GOOD) == (True, 81)
    assert read_count(is_valid_sudoku, BAD) == (False, 49)
    # "up to 243 stored digits": each of 81 digits goes into three sets
    assert 3 * len(walk(full)) == 243 and all(not s["hits"] for s in walk(full))
    # what the middle box holds on the group-by-group card, and row 0 on the cost card
    assert [BAD[r][c] for r, c in BOXES[4] if BAD[r][c] != "."] == ["5", "3", "9", "3", "7", "2"]
    assert [v for v in GOOD[0] if v != "."] == ["1", "4", "2", "9"]


def solvable(board):
    for r in range(9):
        for c in range(9):
            if board[r][c] == ".":
                for d in "123456789":
                    if all(board[y][x] != d for y, x in peers(r, c)):
                        board[r][c] = d
                        ok = solvable(board)
                        board[r][c] = "."
                        if ok:
                            return True
                return False
    return True


def test_valid_does_not_mean_solvable():
    assert is_valid_sudoku(STUCK) and oracle(STUCK)
    assert all(any(STUCK[y][x] == d for y, x in peers(0, 8)) for d in "123456789")
    assert not solvable([row[:] for row in STUCK])


def check_with_boxes(board, number):
    boxes = {}
    for r in range(9):
        for c in range(9):
            if board[r][c] != ".":
                box = boxes.setdefault(number(r, c), set())
                if board[r][c] in box:
                    return False
                box.add(board[r][c])
    return True


def test_the_watch_out_bug():
    assert {box_number(r, c) for r in range(9) for c in range(9)} == set(range(9))
    assert {wrong_box_number(r, c) for r in range(9) for c in range(9)} == set(range(5))
    assert wrong_box_number(0, 3) == wrong_box_number(3, 0) == 1
    assert check_with_boxes(GOOD, box_number) is True
    assert check_with_boxes(GOOD, wrong_box_number) is False


def test_forgetting_to_skip_the_dots():
    seen = set()
    assert any(v in seen or seen.add(v) for v in EMPTY[0])

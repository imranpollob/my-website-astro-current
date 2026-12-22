"""LeetCode 36, Valid Sudoku: three ways to check a partly filled 9 x 9 board.

A board is 9 lists of 9 strings, each "1" to "9" or "." for an empty cell. It is valid when no
digit repeats in any row, any column or any of the nine 3 x 3 boxes. Solvability does not matter.
All three functions read cells only as board[r][c], so read_count() can count their real reads.
"""


def to_board(rows):
    return [list(row) for row in rows]


# The short's own example: valid as it stands (32 digits).
GOOD = to_board([
    "1.42..9..",
    "..91.....",
    ".58......",
    "4...53.19",
    ".359..7.4",
    "..6.72...",
    "..3..4287",
    "64.7...9.",
    "...5...4.",
])
# The same board with one more 3. It clashes only inside the middle box.
FIRST, SECOND = (3, 5), (5, 3)
BAD = [row[:] for row in GOOD]
BAD[SECOND[0]][SECOND[1]] = "3"
# Valid, yet no solution exists: the last cell of row 0 needs a 9, and its column has one.
STUCK = to_board(["12345678."] + ["........."] * 4 + ["........9"] + ["........."] * 3)


def valid_by_looking(board):
    """The obvious way: for every digit, look along its row, its column and its box."""
    for r in range(9):
        for c in range(9):
            d = board[r][c]
            if d == ".":
                continue
            for i in range(9):
                if i != c and board[r][i] == d:
                    return False
                if i != r and board[i][c] == d:
                    return False
            top, left = r // 3 * 3, c // 3 * 3
            for y in range(top, top + 3):
                for x in range(left, left + 3):
                    if (y, x) != (r, c) and board[y][x] == d:
                        return False
    return True


ROWS = [[(r, c) for c in range(9)] for r in range(9)]
COLS = [[(r, c) for r in range(9)] for c in range(9)]
BOXES = [[(top + y, left + x) for y in range(3) for x in range(3)]
         for top in (0, 3, 6) for left in (0, 3, 6)]


def valid_by_groups(board):
    """One rung up: check each of the 27 groups once."""
    for group in ROWS + COLS + BOXES:
        digits = [board[r][c] for r, c in group]
        digits = [d for d in digits if d != "."]
        if len(digits) != len(set(digits)):
            return False
    return True


def is_valid_sudoku(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            d = board[r][c]
            if d == ".":
                continue
            b = r // 3 * 3 + c // 3
            groups = rows[r], cols[c], boxes[b]
            if any(d in g for g in groups):
                return False
            for g in groups:
                g.add(d)
    return True


def box_number(r, c):
    return r // 3 * 3 + c // 3


def wrong_box_number(r, c):
    """The bug on the Watch out card: the times three is missing."""
    return r // 3 + c // 3


class _Row(list):
    def __init__(self, values, tally):
        super().__init__(values)
        self.tally = tally

    def __getitem__(self, i):
        self.tally[0] += 1
        return super().__getitem__(i)


def read_count(check, board):
    """Run check on the board and return (answer, number of cells it read)."""
    tally = [0]
    answer = check([_Row(row, tally) for row in board])
    return answer, tally[0]


def walk(board):
    """The one pass, step by step: one entry per digit visited, with what was remembered before it."""
    seen = {}
    steps = []
    for r in range(9):
        for c in range(9):
            d = board[r][c]
            if d == ".":
                continue
            b = box_number(r, c)
            keys = ("row", r), ("col", c), ("box", b)
            before = tuple(list(seen.get(k, [])) for k in keys)
            hits = tuple(k[0] for k in keys if d in seen.get(k, []))
            steps.append({"r": r, "c": c, "d": d, "b": b, "before": before, "hits": hits, "cell": r * 9 + c + 1})
            if hits:
                return steps
            for k in keys:
                seen.setdefault(k, []).append(d)
    return steps

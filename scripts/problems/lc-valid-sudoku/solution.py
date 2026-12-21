"""Valid Sudoku: repeated comparisons and remembered digits."""


def brute_force(board):
    for r in range(9):
        for c in range(9):
            value = board[r][c]
            if value == '.':
                continue
            for rr in range(9):
                for cc in range(9):
                    if (rr, cc) == (r, c):
                        continue
                    if (rr == r or cc == c or
                        (rr // 3 == r // 3 and cc // 3 == c // 3)):
                        if board[rr][cc] == value:
                            return False
    return True


def remembered(board):
    rows = [set() for _ in range(9)]
    cols = [set() for _ in range(9)]
    boxes = [set() for _ in range(9)]
    for r in range(9):
        for c in range(9):
            value = board[r][c]
            if value == '.':
                continue
            box = (r // 3) * 3 + c // 3
            if value in rows[r] or value in cols[c] or value in boxes[box]:
                return False
            rows[r].add(value)
            cols[c].add(value)
            boxes[box].add(value)
    return True

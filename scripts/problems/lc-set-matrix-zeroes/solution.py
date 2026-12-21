"""LeetCode 73, Set Matrix Zeroes: every rung, Python 3.12. Each function changes the grid in place."""


def set_zeroes_as_you_go(m):
    """The tempting slip: zero a row and a column the moment a zero is seen. It is WRONG."""
    rows, cols = len(m), len(m[0])
    for r in range(rows):
        for c in range(cols):
            if m[r][c] == 0:
                for k in range(cols):
                    m[r][k] = 0
                for k in range(rows):
                    m[k][c] = 0


def set_zeroes_copy(m):
    """Rung 1: look at a copy of the grid, change the original. Extra memory: a whole grid."""
    rows, cols = len(m), len(m[0])
    look = [row[:] for row in m]
    for r in range(rows):
        for c in range(cols):
            if look[r][c] == 0:
                for k in range(cols):
                    m[r][k] = 0
                for k in range(rows):
                    m[k][c] = 0


def set_zeroes_notes(m):
    """Rung 2: one note per row and one per column. Extra memory: rows plus columns."""
    rows, cols = len(m), len(m[0])
    row_zero = [False] * rows
    col_zero = [False] * cols
    for r in range(rows):
        for c in range(cols):
            if m[r][c] == 0:
                row_zero[r] = True
                col_zero[c] = True
    for r in range(rows):
        for c in range(cols):
            if row_zero[r] or col_zero[c]:
                m[r][c] = 0


def set_zeroes(m):
    rows, cols = len(m), len(m[0])
    first_row = 0 in m[0]
    first_col = 0 in [row[0] for row in m]
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][c] == 0:
                m[r][0] = m[0][c] = 0
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][0] == 0 or m[0][c] == 0:
                m[r][c] = 0
    if first_row:
        for c in range(cols):
            m[0][c] = 0
    if first_col:
        for r in range(rows):
            m[r][0] = 0


def set_zeroes_edges_early(m):
    """The order slip: zero the first row and column before the inside. It is WRONG."""
    rows, cols = len(m), len(m[0])
    first_row = 0 in m[0]
    first_col = 0 in [row[0] for row in m]
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][c] == 0:
                m[r][0] = m[0][c] = 0
    if first_row:
        for c in range(cols):
            m[0][c] = 0
    if first_col:
        for r in range(rows):
            m[r][0] = 0
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][0] == 0 or m[0][c] == 0:
                m[r][c] = 0


def set_zeroes_no_flags(m):
    """The flag slip: never remember whether the first row or column had a zero. It is WRONG."""
    rows, cols = len(m), len(m[0])
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][c] == 0:
                m[r][0] = m[0][c] = 0
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][0] == 0 or m[0][c] == 0:
                m[r][c] = 0


def marks(m):
    """The notes the scan writes: the (row, column) cells set to zero in the first row and column, in order."""
    rows, cols = len(m), len(m[0])
    out = []
    for r in range(1, rows):
        for c in range(1, cols):
            if m[r][c] == 0:
                out += [(r, 0), (0, c)]
    return out


def zeroed_by_notes(m):
    """The inside cells the second pass zeroes, in order, as the marks stand after the scan."""
    rows, cols = len(m), len(m[0])
    return [(r, c) for r in range(1, rows) for c in range(1, cols) if m[r][0] == 0 or m[0][c] == 0]

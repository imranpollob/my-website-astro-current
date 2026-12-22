"""Search a 2D Matrix (LeetCode 74): every rung as its own function."""


def search_scan(matrix, target):
    """Rung 1, the obvious way: look at every cell, row by row."""
    for row in matrix:
        for value in row:
            if value == target:
                return True
    return False


def search_row(row, target):
    """Ordinary halving inside one sorted row."""
    low, high = 0, len(row) - 1
    while low <= high:
        mid = (low + high) // 2
        if row[mid] == target:
            return True
        if row[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return False


def search_two(matrix, target):
    """Rung 2: halve over the rows to find the one that can hold the target, then halve inside it."""
    top, bottom = 0, len(matrix) - 1
    while top <= bottom:
        middle = (top + bottom) // 2
        if target < matrix[middle][0]:
            bottom = middle - 1
        elif target > matrix[middle][-1]:
            top = middle + 1
        else:
            return search_row(matrix[middle], target)
    return False


def search_matrix(matrix, target):
    """Rung 3: one halving search over the grid read as a single sorted line."""
    rows, cols = len(matrix), len(matrix[0])
    low, high = 0, rows * cols - 1
    while low <= high:
        mid = (low + high) // 2
        value = matrix[mid // cols][mid % cols]
        if value == target:
            return True
        if value < target:
            low = mid + 1
        else:
            high = mid - 1
    return False


def search_bug(matrix, target):
    """The classic slip: dividing by the number of rows instead of the number of columns."""
    rows, cols = len(matrix), len(matrix[0])
    low, high = 0, rows * cols - 1
    while low <= high:
        mid = (low + high) // 2
        value = matrix[mid // rows][mid % rows]
        if value == target:
            return True
        if value < target:
            low = mid + 1
        else:
            high = mid - 1
    return False


# ---------- traces for the figures (same loops, recording each step) ----------

def trace_scan(matrix, target):
    """Cells looked at, as (row, column), and the answer."""
    seen = []
    for r, row in enumerate(matrix):
        for c, value in enumerate(row):
            seen.append((r, c))
            if value == target:
                return seen, True
    return seen, False


def trace_row(row, target):
    """Steps of search_row: (low, mid, high, move) with move 'hit', 'low' or 'high'; then the answer."""
    steps, low, high = [], 0, len(row) - 1
    while low <= high:
        mid = (low + high) // 2
        if row[mid] == target:
            steps.append((low, mid, high, "hit"))
            return steps, True
        if row[mid] < target:
            steps.append((low, mid, high, "low"))
            low = mid + 1
        else:
            steps.append((low, mid, high, "high"))
            high = mid - 1
    return steps, False


def trace_rows(matrix, target):
    """Row steps of search_two: (top, middle, bottom, move) with move 'hit', 'down' or 'up';
    then the row that can hold the target, or None."""
    steps, top, bottom = [], 0, len(matrix) - 1
    while top <= bottom:
        middle = (top + bottom) // 2
        if target < matrix[middle][0]:
            steps.append((top, middle, bottom, "up"))
            bottom = middle - 1
        elif target > matrix[middle][-1]:
            steps.append((top, middle, bottom, "down"))
            top = middle + 1
        else:
            steps.append((top, middle, bottom, "hit"))
            return steps, middle
    return steps, None


def trace_one(matrix, target):
    """Steps of search_matrix: (low, mid, high, row, column, move); then the final (low, high) and the answer."""
    cols = len(matrix[0])
    steps, low, high = [], 0, len(matrix) * cols - 1
    while low <= high:
        mid = (low + high) // 2
        r, c = mid // cols, mid % cols
        if matrix[r][c] == target:
            steps.append((low, mid, high, r, c, "hit"))
            return steps, (low, high), True
        if matrix[r][c] < target:
            steps.append((low, mid, high, r, c, "low"))
            low = mid + 1
        else:
            steps.append((low, mid, high, r, c, "high"))
            high = mid - 1
    return steps, (low, high), False

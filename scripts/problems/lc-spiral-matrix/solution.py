"""LeetCode 54, Spiral Matrix. Every rung is its own function.

Rung 1: walk one step at a time, keep a grid of marks, turn right when blocked.
Rung 2: no marks. Keep four walls (top, bottom, left, right) around the unread rectangle,
        read one side at a time and move that wall in.
"""

DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # right, down, left, up
NAMES = ["right", "down", "left", "up"]


def spiral_visited(matrix):
    m, n = len(matrix), len(matrix[0])
    seen = [[False] * n for _ in range(m)]
    out = []
    r = c = d = 0
    for _ in range(m * n):
        out.append(matrix[r][c])
        seen[r][c] = True
        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
            d = (d + 1) % 4
            nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        r, c = nr, nc
    return out


def spiral_order(matrix):
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    out = []
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                out.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                out.append(matrix[r][left])
            left += 1
    return out


# ---- the two bugs the "Watch out" card shows (not rungs; they are wrong on purpose) ----
def spiral_no_bottom_guard(matrix):
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    out = []
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(matrix[r][right])
        right -= 1
        for c in range(right, left - 1, -1):  # no "if top <= bottom"
            out.append(matrix[bottom][c])
        bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):
                out.append(matrix[r][left])
            left += 1
    return out


def spiral_no_left_guard(matrix):
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    out = []
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):
                out.append(matrix[bottom][c])
            bottom -= 1
        for r in range(bottom, top - 1, -1):  # no "if left <= right"
            out.append(matrix[r][left])
        left += 1
    return out


# ---- traces for the animations ----
def visited_trace(matrix):
    """One event per step: (row, col, direction index used to reach the next cell, turned, blocked cell or None)."""
    m, n = len(matrix), len(matrix[0])
    seen = [[False] * n for _ in range(m)]
    events = []
    r = c = d = 0
    for _ in range(m * n):
        seen[r][c] = True
        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        blocked = None
        turned = False
        if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
            blocked = (nr, nc)
            d = (d + 1) % 4
            nr, nc = r + DIRS[d][0], c + DIRS[d][1]
            turned = True
        events.append((r, c, d, turned, blocked))
        r, c = nr, nc
    return events


def walls_trace(matrix):
    """The sides read in order: (side name, [(row, col), ...], (top, bottom, left, right) after the wall moved, skipped)."""
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    sides = []
    while top <= bottom and left <= right:
        cells = [(top, c) for c in range(left, right + 1)]
        top += 1
        sides.append(("top", cells, (top, bottom, left, right)))
        cells = [(r, right) for r in range(top, bottom + 1)]
        right -= 1
        sides.append(("right", cells, (top, bottom, left, right)))
        if top <= bottom:
            cells = [(bottom, c) for c in range(right, left - 1, -1)]
            bottom -= 1
            sides.append(("bottom", cells, (top, bottom, left, right)))
        else:
            sides.append(("bottom-skipped", [], (top, bottom, left, right)))
        if left <= right:
            cells = [(r, left) for r in range(bottom, top - 1, -1)]
            left += 1
            sides.append(("left", cells, (top, bottom, left, right)))
        else:
            sides.append(("left-skipped", [], (top, bottom, left, right)))
    return sides


def turns(m, n):
    """How many times the visited walk turns right (the last step does not turn)."""
    return sum(1 for e in visited_trace([[0] * n for _ in range(m)]) if e[3])


def nonempty_sides(m, n):
    return sum(1 for s in walls_trace([[0] * n for _ in range(m)]) if s[1])

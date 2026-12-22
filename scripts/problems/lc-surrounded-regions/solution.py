"""Surrounded Regions (LeetCode 130): every rung of the short, each a real solution.

The board holds "X" and "O". Cells join up, down, left and right. A region of "O" cells with
no cell on the edge of the board is captured: all of its cells become "X". The board is
changed in place and nothing is returned.
"""
from collections import deque


def near(board, r, c):
    for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
        if 0 <= a < len(board) and 0 <= b < len(board[0]):
            yield a, b


def on_edge(board, r, c):
    return r in (0, len(board) - 1) or c in (0, len(board[0]) - 1)


# ---------- rung 1, the obvious way: every O searches its region for an edge cell ----------
def search(board, r, c):
    """Walk the region from (r, c) until an edge cell turns up.
    Returns (found an edge, the cells visited in order)."""
    seen = {(r, c)}
    queue = deque([(r, c)])
    visited = []
    while queue:
        r, c = queue.popleft()
        visited.append((r, c))
        if on_edge(board, r, c):
            return True, visited
        for a, b in near(board, r, c):
            if board[a][b] == "O" and (a, b) not in seen:
                seen.add((a, b))
                queue.append((a, b))
    return False, visited


def solve_brute(board):
    trapped = []
    for r in range(len(board)):
        for c in range(len(board[0])):
            if board[r][c] == "O" and not search(board, r, c)[0]:
                trapped.append((r, c))
    for r, c in trapped:
        board[r][c] = "X"


# ---------- rung 2: walk each region once, then give all of it one answer ----------
def regions(board):
    """Every O region as (cells in walk order, does it touch the edge)."""
    seen = set()
    found = []
    for r in range(len(board)):
        for c in range(len(board[0])):
            if board[r][c] != "O" or (r, c) in seen:
                continue
            seen.add((r, c))
            region = [(r, c)]
            safe = False
            for x, y in region:  # the list grows while we walk it
                safe = safe or on_edge(board, x, y)
                for a, b in near(board, x, y):
                    if board[a][b] == "O" and (a, b) not in seen:
                        seen.add((a, b))
                        region.append((a, b))
            found.append((region, safe))
    return found


def solve_by_region(board):
    for region, safe in regions(board):
        if not safe:
            for r, c in region:
                board[r][c] = "X"


# ---------- rung 3: flood in from the edge, mark safe cells, rewrite once ----------
def flood(board, r, c):
    if board[r][c] != "O":
        return
    board[r][c] = "S"
    queue = deque([(r, c)])
    while queue:
        r, c = queue.popleft()
        for a, b in near(board, r, c):
            if board[a][b] == "O":
                board[a][b] = "S"
                queue.append((a, b))


def solve(board):
    rows, cols = len(board), len(board[0])
    for r in range(rows):
        flood(board, r, 0)
        flood(board, r, cols - 1)
    for c in range(cols):
        flood(board, 0, c)
        flood(board, rows - 1, c)
    for r in range(rows):
        for c in range(cols):
            if board[r][c] == "O":
                board[r][c] = "X"
            elif board[r][c] == "S":
                board[r][c] = "O"


# ---------- the bug the "watch out" card warns about ----------
def solve_wrong_order(board):
    """Bug: restore the safe cells first, then capture every O, safe ones included."""
    rows, cols = len(board), len(board[0])
    for r in range(rows):
        flood(board, r, 0)
        flood(board, r, cols - 1)
    for c in range(cols):
        flood(board, 0, c)
        flood(board, rows - 1, c)
    for old, new in (("S", "O"), ("O", "X")):
        for r in range(rows):
            for c in range(cols):
                if board[r][c] == old:
                    board[r][c] = new


# ---------- traces for the figures ----------
def mark_order(board):
    """The cells solve() marks safe, in the order it marks them. Does not change the board."""
    b = [row[:] for row in board]
    rows, cols = len(b), len(b[0])
    order = []

    def run(r, c):
        if b[r][c] != "O":
            return
        b[r][c] = "S"
        order.append((r, c))
        queue = deque([(r, c)])
        while queue:
            x, y = queue.popleft()
            for p, q in near(b, x, y):
                if b[p][q] == "O":
                    b[p][q] = "S"
                    order.append((p, q))
                    queue.append((p, q))

    for r in range(rows):
        run(r, 0)
        run(r, cols - 1)
    for c in range(cols):
        run(0, c)
        run(rows - 1, c)
    return order

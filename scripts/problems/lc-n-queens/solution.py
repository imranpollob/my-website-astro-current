"""N-Queens (LeetCode 51): every rung of the short, each a real solution.

Return every way to place n queens on an n by n board so that no two attack each
other. An answer is a list of n strings, with "Q" for a queen and "." for an empty square.
"""
from itertools import product


def attacks(r1, c1, r2, c2):
    return r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2)


def solve_every_board(n):
    """The obvious way: one queen in each row, every mix of columns, checked when full."""
    out = []
    for queens in product(range(n), repeat=n):
        squares = list(enumerate(queens))
        if not any(attacks(*a, *b) for i, a in enumerate(squares) for b in squares[:i]):
            out.append(draw(queens, n))
    return out


def safe(queens, c):
    """Look at the queens above, one by one, until one attacks column c of the next row."""
    r = len(queens)
    for row, col in enumerate(queens):
        if col == c or r - row == abs(c - col):
            return False
    return True


def solve_scan(n):
    """Check each queen as it is placed, by looking back at every queen above."""
    queens, out = [], []

    def place(r):
        if r == n:
            out.append(draw(queens, n))
            return
        for c in range(n):
            if safe(queens, c):
                queens.append(c)
                place(r + 1)
                queens.pop()

    place(0)
    return out


def solve_n_queens(n):
    cols, down, up = set(), set(), set()
    queens, out = [], []

    def place(r):
        if r == n:
            out.append(draw(queens, n))
            return
        for c in range(n):
            d, u = r - c, r + c
            if c in cols or d in down or u in up:
                continue
            queens.append(c)
            cols.add(c)
            down.add(d)
            up.add(u)
            place(r + 1)
            queens.pop()
            cols.remove(c)
            down.remove(d)
            up.remove(u)

    place(0)
    return out


def draw(queens, n):
    rows = []
    for c in queens:
        right = "." * (n - c - 1)
        rows.append("." * c + "Q" + right)
    return rows


# ---------- the bug on the watch out card, and the events the walks show ----------

def trace(n, free_up=True):
    """Events of solve_n_queens: ("place", r, c), ("skip", r, c, why), ("found", queens),
    ("dead", r) when a row had no safe square, ("undo", r, c, up set after it).
    free_up=False leaves out the line that frees the up diagonals."""
    cols, down, up = set(), set(), set()
    queens, events = [], []

    def place(r):
        if r == n:
            events.append(("found", tuple(queens)))
            return
        placed = False
        for c in range(n):
            d, u = r - c, r + c
            why = "col" if c in cols else "down" if d in down else "up" if u in up else ""
            if why:
                events.append(("skip", r, c, why))
                continue
            placed = True
            queens.append(c)
            cols.add(c)
            down.add(d)
            up.add(u)
            events.append(("place", r, c))
            place(r + 1)
            queens.pop()
            cols.remove(c)
            down.remove(d)
            if free_up:
                up.remove(u)
            events.append(("undo", r, c, frozenset(up)))
        if not placed:
            events.append(("dead", r))

    place(0)
    return events


def looks(queens, c):
    """How many queens safe(queens, c) looks at before it can answer."""
    r = len(queens)
    for k, col in enumerate(queens):
        if col == c or r - k == abs(c - col):
            return k + 1
    return r

"""Rotate Image (LeetCode 48): every rung as its own function. All of them turn m a quarter turn clockwise."""


def rotate_copy(m):
    """The obvious way: fill a second grid, then write it back."""
    n = len(m)
    out = [[0] * n for _ in range(n)]
    for r in range(n):
        for c in range(n):
            out[c][n - 1 - r] = m[r][c]
    for r in range(n):
        m[r][:] = out[r]


def rotate(m):
    n = len(m)
    for i in range(n):
        for j in range(i + 1, n):
            m[i][j], m[j][i] = m[j][i], m[i][j]
    for row in m:
        row.reverse()


def rotate_ring(m):
    """Another view: four cells at a time, one value held in a spare."""
    n = len(m)
    for i in range(n // 2):
        for j in range(i, n - 1 - i):
            spare = m[i][j]
            m[i][j] = m[n - 1 - j][i]
            m[n - 1 - j][i] = m[n - 1 - i][n - 1 - j]
            m[n - 1 - i][n - 1 - j] = m[j][n - 1 - i]
            m[j][n - 1 - i] = spare


def rotate_straight_write(m):
    """WRONG, for the card on why cells cannot just move home: each write lands on a value not yet moved."""
    n = len(m)
    for r in range(n):
        for c in range(n):
            m[c][n - 1 - r] = m[r][c]


def rotate_double_swap(m):
    """WRONG, the watch-out: the inner loop starts at 0, so every pair is swapped twice."""
    n = len(m)
    for i in range(n):
        for j in range(n):
            m[i][j], m[j][i] = m[j][i], m[i][j]
    for row in m:
        row.reverse()


def rotate_mirror_first(m):
    """WRONG for clockwise, the watch-out: reversing the rows first turns the grid the other way."""
    n = len(m)
    for row in m:
        row.reverse()
    for i in range(n):
        for j in range(i + 1, n):
            m[i][j], m[j][i] = m[j][i], m[i][j]


def flip_swaps(n):
    """The cell pairs the first loop of rotate swaps, in order, as ((row, col), (row, col))."""
    return [((i, j), (j, i)) for i in range(n) for j in range(i + 1, n)]


def reverse_swaps(n):
    """The cell pairs row.reverse() swaps, row by row."""
    return [((r, c), (r, n - 1 - c)) for r in range(n) for c in range(n // 2)]


def ring_moves(n, i, j):
    """One ring of rotate_ring: the cell each write reads from, as (target, source), spare first."""
    t = (i, j)
    l = (n - 1 - j, i)
    b = (n - 1 - i, n - 1 - j)
    r = (j, n - 1 - i)
    return [("spare", t), (t, l), (l, b), (b, r), (r, "spare")]

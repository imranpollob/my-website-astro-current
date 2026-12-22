"""Longest Increasing Path in a Matrix (LeetCode 329): every rung of the short, each a real solution.

From a cell you may step up, down, left or right, but only onto a bigger number.
Return how many cells the longest such path visits. The path may start anywhere.
"""


def higher(grid, cell):
    r, c = cell
    near = [(r - 1, c), (r + 1, c),
            (r, c - 1), (r, c + 1)]
    found = []
    for nr, nc in near:
        if not 0 <= nr < len(grid):
            continue
        if not 0 <= nc < len(grid[0]):
            continue
        if grid[nr][nc] > grid[r][c]:
            found.append((nr, nc))
    return found


def all_cells(grid):
    return [(r, c) for r in range(len(grid))
            for c in range(len(grid[0]))]


def longest_path_plain(grid):
    def climb(cell):
        ahead = 0
        for n in higher(grid, cell):
            ahead = max(ahead, climb(n))
        return 1 + ahead

    return max(map(climb, all_cells(grid)))


def longest_path_memo(grid):
    best = {}

    def climb(cell):
        if cell in best:
            return best[cell]
        ahead = 0
        for n in higher(grid, cell):
            ahead = max(ahead, climb(n))
        best[cell] = 1 + ahead
        return best[cell]

    return max(map(climb, all_cells(grid)))


def high_to_low(grid):
    def number(cell):
        return grid[cell[0]][cell[1]]
    cells = all_cells(grid)
    cells.sort(key=number, reverse=True)
    return cells


def longest_path(grid):
    best = {}
    for cell in high_to_low(grid):
        ahead = 0
        for n in higher(grid, cell):
            ahead = max(ahead, best[n])
        best[cell] = 1 + ahead
    return max(best.values())


# ---------- helpers for the figures and tests (not shown on cards) ----------

def longest_path_ties_bug(grid):
    """The watch-out card: the plain climb, but stepping onto equal numbers too. Never ends on a tie."""
    def climb(cell):
        r, c = cell
        ahead = 0
        for nr, nc in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] >= grid[r][c]:
                ahead = max(ahead, climb((nr, nc)))
        return 1 + ahead

    return max(map(climb, all_cells(grid)))


def plain_calls(grid):
    """How many times the plain climb runs for each cell, over all starts."""
    count = dict.fromkeys(all_cells(grid), 0)

    def climb(cell):
        count[cell] += 1
        for n in higher(grid, cell):
            climb(n)

    for cell in all_cells(grid):
        climb(cell)
    return count


def memo_trace(grid):
    """Events of the memoised version, in order: ("start", cell) from the scan, ("call", cell),
    ("save", cell, value), ("lookup", caller or None, cell, value)."""
    best, ev = {}, []

    def climb(cell, caller=None):
        if cell in best:
            ev.append(("lookup", caller, cell, best[cell]))
            return best[cell]
        ev.append(("call", cell))
        ahead = 0
        for n in higher(grid, cell):
            ahead = max(ahead, climb(n, cell))
        best[cell] = 1 + ahead
        ev.append(("save", cell, best[cell]))
        return best[cell]

    for cell in all_cells(grid):
        ev.append(("start", cell))
        climb(cell)
    return best, ev


def fill_trace(grid):
    """For each cell in fill order: (cell, [(neighbour, its saved value), ...], value)."""
    best, steps = {}, []
    for cell in high_to_low(grid):
        reads = [(n, best[n]) for n in higher(grid, cell)]
        best[cell] = 1 + max((v for _, v in reads), default=0)
        steps.append((cell, reads, best[cell]))
    return best, steps


def longest_paths(grid):
    """Every longest path, as lists of cells."""
    best, _ = fill_trace(grid)

    def grow(path):
        nxt = [n for n in higher(grid, path[-1]) if best[n] == best[path[-1]] - 1]
        return [p for n in nxt for p in grow(path + [n])] if nxt else [path]

    top = max(best.values())
    return [p for cell in all_cells(grid) if best[cell] == top for p in grow([cell])]


def slope(n):
    """An n by n grid where every step right or down climbs: the plain way's hard case."""
    return [[r + c for c in range(n)] for r in range(n)]


def slope_calls(n):
    """Calls the plain climb makes on slope(n), by recurrence instead of by running it."""
    calls = [[0] * (n + 1) for _ in range(n + 1)]
    for r in range(n - 1, -1, -1):
        for c in range(n - 1, -1, -1):
            calls[r][c] = 1 + calls[r + 1][c] + calls[r][c + 1]
    return sum(map(sum, calls))


def snake(n):
    """1, 2, 3, ... winding down one column and up the next: one path climbs through every cell.
    With the up, down, left, right order of `higher`, the memoised calls follow it all the way."""
    return [[c * n + (r if c % 2 == 0 else n - 1 - r) + 1 for c in range(n)] for r in range(n)]


def memo_depth(grid):
    """The most calls that wait at once in the memoised version."""
    deepest = now = 0
    _, ev = memo_trace(grid)
    for e in ev:
        now += {"call": 1, "save": -1}.get(e[0], 0)
        deepest = max(deepest, now)
    return deepest

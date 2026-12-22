"""LeetCode 695, Max Area of Island: three rungs, one buggy version, and the traces the figures use.

grid is a list of rows. Each cell is the number 1 (land) or 0 (water), as on LeetCode.
Land cells that share a side belong to one island. The area of an island is its number of cells.
No function here changes the grid it is given.
"""

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))  # down, up, right, left


def new_land(grid, seen, r, c):
    if not 0 <= r < len(grid):
        return False
    if not 0 <= c < len(grid[0]):
        return False
    return grid[r][c] == 1 and (r, c) not in seen


# ---------- the flood with our own stack (used by the obvious way and the final rung) ----------
def measure(grid, seen, r, c):
    seen.add((r, c))
    stack = [(r, c)]
    area = 0
    while stack:
        r, c = stack.pop()
        area += 1
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if new_land(grid, seen, nr, nc):
                seen.add((nr, nc))
                stack.append((nr, nc))
    return area


# ---------- Rung 1: the obvious way, measure from every land cell, remembering nothing ----------
def max_area_every_cell(grid):
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 1:
                area = measure(grid, set(), r, c)
                best = max(best, area)
    return best


# ---------- Rung 2: measure each island once, with recursion ----------
def area_from(grid, seen, r, c):
    if not new_land(grid, seen, r, c):
        return 0
    seen.add((r, c))
    area = 1
    for dr, dc in DIRS:
        area += area_from(grid, seen, r + dr, c + dc)
    return area


def max_area_recursive(grid):
    seen = set()
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            area = area_from(grid, seen, r, c)
            best = max(best, area)
    return best


# ---------- Rung 3: measure each island once, with a stack, so no deep recursion ----------
def max_area(grid):
    seen = set()
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if new_land(grid, seen, r, c):
                area = measure(grid, seen, r, c)
                best = max(best, area)
    return best


# ---------- The bug the "Watch out" card shows: a cell is marked only when popped ----------
def measure_late_mark(grid, seen, r, c):
    stack = [(r, c)]
    area = 0
    while stack:
        r, c = stack.pop()
        seen.add((r, c))
        area += 1
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if new_land(grid, seen, nr, nc):
                stack.append((nr, nc))
    return area


def max_area_late_mark(grid):
    seen = set()
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if new_land(grid, seen, r, c):
                area = measure_late_mark(grid, seen, r, c)
                best = max(best, area)
    return best


# ---------- Traces for the figures (the same logic, recording what happens) ----------
def stack_trace(grid, r, c, late=False):
    """One entry per pop: (cell taken, cells pushed, stack after, area after).
    late=True follows the buggy version that marks a cell only when it is popped."""
    seen = set() if late else {(r, c)}
    stack = [(r, c)]
    steps = []
    area = 0
    while stack:
        cr, cc = stack.pop()
        if late:
            seen.add((cr, cc))
        area += 1
        pushed = []
        for dr, dc in DIRS:
            nr, nc = cr + dr, cc + dc
            if new_land(grid, seen, nr, nc):
                if not late:
                    seen.add((nr, nc))
                stack.append((nr, nc))
                pushed.append((nr, nc))
        steps.append(((cr, cc), pushed, list(stack), area))
    return steps


def recursion_trace(grid, r, c):
    """The calls area_from() makes from (r, c) that reach new land, as events in order:
    ("call", cell, parent) and ("return", cell, parent, area)."""
    seen = set()
    events = []

    def go(r, c, parent):
        seen.add((r, c))
        events.append(("call", (r, c), parent))
        area = 1
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if new_land(grid, seen, nr, nc):
                area += go(nr, nc, (r, c))
        events.append(("return", (r, c), parent, area))
        return area

    go(r, c, None)
    return events


def scan_trace(grid):
    """For each island, in scan order: (start cell, cells in the order measure() takes them).
    Also the best area after each island."""
    seen = set()
    islands, bests = [], []
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if new_land(grid, seen, r, c):
                order = [step[0] for step in stack_trace(grid, r, c)]
                seen.update(order)
                islands.append(((r, c), order))
                best = max(best, len(order))
                bests.append(best)
    return islands, bests


def visits_every_cell(grid):
    """How many cells the obvious way takes off a stack. measure() adds one per cell it takes,
    so its return value is that count."""
    return sum(measure(grid, set(), r, c)
               for r in range(len(grid)) for c in range(len(grid[0])) if grid[r][c] == 1)

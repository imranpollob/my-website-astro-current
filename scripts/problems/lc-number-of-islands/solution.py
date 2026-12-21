"""LeetCode 200, Number of Islands: three rungs, plus the traces the figures use.

grid is a list of rows. Each cell is the text "1" (land) or "0" (water), as on LeetCode.
Land cells that touch up, down, left or right belong to one island.
No rung changes the grid it is given.
"""
from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


# ---------- Rung 1: the obvious way, sweeping labels until nothing changes ----------
def count_islands_sweeps(grid):
    rows, cols = len(grid), len(grid[0])
    label = [[r * cols + c + 1 if grid[r][c] == "1" else 0 for c in range(cols)] for r in range(rows)]
    changed = True
    while changed:
        changed = False
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                        if label[nr][nc] < label[r][c]:
                            label[r][c] = label[nr][nc]
                            changed = True
    return len({label[r][c] for r in range(rows) for c in range(cols) if grid[r][c] == "1"})


# ---------- Rung 2: scan, and flood each unseen island once (recursive) ----------
def can_flood(grid, seen, r, c):
    if not 0 <= r < len(grid):
        return False
    if not 0 <= c < len(grid[0]):
        return False
    if grid[r][c] != "1":
        return False
    return (r, c) not in seen


def flood_recursive(grid, seen, r, c):
    seen.add((r, c))
    for dr, dc in DIRS:
        if can_flood(grid, seen, r + dr, c + dc):
            flood_recursive(grid, seen, r + dr, c + dc)


def count_islands_recursive(grid):
    seen = set()
    count = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if can_flood(grid, seen, r, c):
                count += 1
                flood_recursive(grid, seen, r, c)
    return count


# ---------- Rung 3: the same flood with a queue, so no deep recursion ----------
def flood(grid, seen, r, c):
    seen.add((r, c))
    queue = deque([(r, c)])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if can_flood(grid, seen, nr, nc):
                seen.add((nr, nc))
                queue.append((nr, nc))


def count_islands(grid):
    seen = set()
    count = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if can_flood(grid, seen, r, c):
                count += 1
                flood(grid, seen, r, c)
    return count


# ---------- The bug the "Watch out" card shows: no lower bound, so -1 wraps round ----------
def count_islands_wrap_bug(grid):
    def can(seen, r, c):
        if r >= len(grid) or c >= len(grid[0]):
            return False
        return grid[r][c] == "1" and (r, c) not in seen

    seen = set()
    count = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if can(seen, r, c):
                count += 1
                seen.add((r, c))
                queue = deque([(r, c)])
                while queue:
                    r0, c0 = queue.popleft()
                    for dr, dc in DIRS:
                        nr, nc = r0 + dr, c0 + dc
                        if can(seen, nr, nc):
                            seen.add((nr, nc))
                            queue.append((nr, nc))
    return count


# ---------- Traces for the figures (the same logic, recording what happens) ----------
def sweep_trace(grid):
    """The label grids: before any sweep, then after each sweep, ending with the sweep that changes nothing.
    Also the cells whose label changed in each sweep, and the sweep count."""
    rows, cols = len(grid), len(grid[0])
    label = [[r * cols + c + 1 if grid[r][c] == "1" else 0 for c in range(cols)] for r in range(rows)]
    states = [[row[:] for row in label]]
    changes = []
    changed = True
    while changed:
        changed = False
        ch = []
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1":
                    continue
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                        if label[nr][nc] < label[r][c]:
                            label[r][c] = label[nr][nc]
                            changed = True
                            if (r, c) not in ch:
                                ch.append((r, c))
        states.append([row[:] for row in label])
        changes.append(ch)
    return states, changes


def sweep_count(grid):
    return len(sweep_trace(grid)[1])


def flood_order(grid, r, c):
    """Cells in the order flood() puts them in `seen`, with the queue contents after each one is taken.
    Returns (order, ring) where ring[cell] is its distance from (r, c)."""
    seen = {(r, c)}
    queue = deque([(r, c)])
    order = [(r, c)]
    ring = {(r, c): 0}
    while queue:
        cr, cc = queue.popleft()
        for dr, dc in DIRS:
            nr, nc = cr + dr, cc + dc
            if can_flood(grid, seen, nr, nc):
                seen.add((nr, nc))
                queue.append((nr, nc))
                order.append((nr, nc))
                ring[(nr, nc)] = ring[(cr, cc)] + 1
    return order, ring


def queue_trace(grid, r, c):
    """For flood(): one entry per queue pop, (cell taken, cells added, queue after)."""
    seen = {(r, c)}
    queue = deque([(r, c)])
    steps = []
    while queue:
        cr, cc = queue.popleft()
        added = []
        for dr, dc in DIRS:
            nr, nc = cr + dr, cc + dc
            if can_flood(grid, seen, nr, nc):
                seen.add((nr, nc))
                queue.append((nr, nc))
                added.append((nr, nc))
        steps.append(((cr, cc), added, list(queue)))
    return steps


def scan_trace(grid):
    """For each island, in scan order: (cell where the scan starts a flood, flood order).
    Also how many land cells the scan met that were already seen."""
    seen = set()
    islands = []
    skipped = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] != "1":
                continue
            if can_flood(grid, seen, r, c):
                order, _ = flood_order(grid, r, c)
                seen.update(order)
                islands.append(((r, c), order))
            else:
                skipped += 1
    return islands, skipped


def recursion_depth(grid):
    """The deepest chain of nested calls count_islands_recursive makes (no recursion limit in force)."""
    seen = set()
    deepest = 0
    stack = []

    def go(r, c, depth):
        nonlocal deepest
        deepest = max(deepest, depth)
        seen.add((r, c))
        for dr, dc in DIRS:
            if can_flood(grid, seen, r + dr, c + dc):
                go(r + dr, c + dc, depth + 1)

    import sys
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(200_000)
    try:
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if can_flood(grid, seen, r, c):
                    go(r, c, 1)
    finally:
        sys.setrecursionlimit(old)
    return deepest


def snake(n):
    """An n by n grid holding one long winding island: full rows joined by one cell at alternate ends."""
    rows = []
    for r in range(n):
        if r % 2 == 0:
            rows.append("1" * n)
        elif r % 4 == 1:
            rows.append("0" * (n - 1) + "1")
        else:
            rows.append("1" + "0" * (n - 1))
    return [list(row) for row in rows]

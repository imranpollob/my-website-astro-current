"""LeetCode 994, Rotting Oranges: two rungs, two classic bugs, and the traces the figures use.

grid is a list of rows. Each cell is 0 (empty), 1 (fresh orange) or 2 (rotten orange).
Every minute, each fresh orange that touches a rotten one up, down, left or right turns rotten.
Return the first minute with no fresh orange, or -1 if that never happens.
No rung changes the grid it is given.
"""
from collections import deque

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def is_fresh(grid, r, c):
    if not 0 <= r < len(grid):
        return False
    if not 0 <= c < len(grid[0]):
        return False
    return grid[r][c] == 1


# ---------- Rung 1: the obvious way, play the clock and reread the whole grid ----------
def minute_by_minute(grid):
    grid = [row[:] for row in grid]
    minutes = 0
    while True:
        turning = []
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[r][c] != 2:
                    continue
                for dr, dc in DIRS:
                    if is_fresh(grid, r + dr, c + dc):
                        turning.append((r + dr, c + dc))
        if not turning:
            break
        for r, c in turning:
            grid[r][c] = 2
        minutes += 1
    if any(1 in row for row in grid):
        return -1
    return minutes


# ---------- Rung 2: one line holding only the newest rot, started from every rotten orange ----------
def setup(grid):
    queue, fresh = deque(), 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 2:
                queue.append((r, c))
            elif grid[r][c] == 1:
                fresh += 1
    return queue, fresh


def oranges_rotting(grid):
    grid = [row[:] for row in grid]
    queue, fresh = setup(grid)
    minutes = 0
    while queue and fresh:
        for _ in range(len(queue)):
            r, c = queue.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if is_fresh(grid, nr, nc):
                    grid[nr][nc] = 2
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1
    return -1 if fresh else minutes


# ---------- The bug on "Turn them together": changing oranges while still reading the grid ----------
def in_place_bug(grid):
    grid = [row[:] for row in grid]
    minutes = 0
    changed = True
    while changed:
        changed = False
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[r][c] != 2:
                    continue
                for dr, dc in DIRS:
                    if is_fresh(grid, r + dr, c + dc):
                        grid[r + dr][c + dc] = 2
                        changed = True
        if changed:
            minutes += 1
    if any(1 in row for row in grid):
        return -1
    return minutes


# ---------- The bug on "Watch out": the loop forgets to ask whether anything is still fresh ----------
def extra_minute_bug(grid):
    grid = [row[:] for row in grid]
    queue, fresh = setup(grid)
    minutes = 0
    while queue:
        for _ in range(len(queue)):
            r, c = queue.popleft()
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if is_fresh(grid, nr, nc):
                    grid[nr][nc] = 2
                    fresh -= 1
                    queue.append((nr, nc))
        minutes += 1
    return -1 if fresh else minutes


# ---------- Traces for the figures (the same logic, recording what happens) ----------
def walk_trace(grid):
    """oranges_rotting(), one entry per minute: (cells taken from the line, cells that rot, line after, fresh after)."""
    grid = [row[:] for row in grid]
    queue, fresh = setup(grid)
    steps = []
    while queue and fresh:
        taken, added = [], []
        for _ in range(len(queue)):
            r, c = queue.popleft()
            taken.append((r, c))
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if is_fresh(grid, nr, nc):
                    grid[nr][nc] = 2
                    fresh -= 1
                    queue.append((nr, nc))
                    added.append((nr, nc))
        steps.append((taken, added, list(queue), fresh))
    return steps


def rot_minutes(grid):
    """{cell: minute it rots}, with the starting rotten oranges at minute 0."""
    minutes = {cell: 0 for cell in setup(grid)[0]}
    for m, (_, added, _, _) in enumerate(walk_trace(grid), 1):
        for cell in added:
            minutes[cell] = m
    return minutes


def reread_cost(grid):
    """For minute_by_minute(): (passes over the grid, cells read in all, {rotten cell: passes that checked it})."""
    grid = [row[:] for row in grid]
    passes, checked = 0, {}
    while True:
        passes += 1
        turning = []
        for r in range(len(grid)):
            for c in range(len(grid[0])):
                if grid[r][c] != 2:
                    continue
                checked[(r, c)] = checked.get((r, c), 0) + 1
                for dr, dc in DIRS:
                    if is_fresh(grid, r + dr, c + dc):
                        turning.append((r + dr, c + dc))
        if not turning:
            break
        for r, c in turning:
            grid[r][c] = 2
    return passes, passes * len(grid) * len(grid[0]), checked


def line_cost(grid):
    """For oranges_rotting(): cells read by setup, plus neighbour checks made by the loop."""
    taken = sum(len(step[0]) for step in walk_trace(grid))
    return len(grid) * len(grid[0]) + taken * len(DIRS)


def snake(n):
    """An n by n grid holding one winding trail of oranges: full rows joined by one cell at alternate ends.
    The orange at the top left starts rotten."""
    grid = []
    for r in range(n):
        if r % 2 == 0:
            grid.append([1] * n)
        elif r % 4 == 1:
            grid.append([0] * (n - 1) + [1])
        else:
            grid.append([1] + [0] * (n - 1))
    grid[0][0] = 2
    return grid

from collections import deque


def neighbours(r, c):
    return [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]


def is_land(grid, r, c):
    if not 0 <= r < len(grid):
        return False
    if not 0 <= c < len(grid[0]):
        return False
    return grid[r][c] == 1


def flood(grid, r, c):
    if not is_land(grid, r, c):
        return
    grid[r][c] = 2
    for nr, nc in neighbours(r, c):
        flood(grid, nr, nc)


def count_islands(grid):
    count = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 1:
                flood(grid, r, c)
                count += 1
    return count


def flood_bfs(grid, r, c):
    queue = deque([(r, c)])
    grid[r][c] = 2
    while queue:
        r, c = queue.popleft()
        for nr, nc in neighbours(r, c):
            if is_land(grid, nr, nc):
                grid[nr][nc] = 2
                queue.append((nr, nc))


def count_islands_bfs(grid):
    count = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] == 1:
                flood_bfs(grid, r, c)
                count += 1
    return count


# ---------- Traces for the figures (same logic, recording the order) ----------

def dfs_order(grid, r, c):
    """Cells in the order flood() marks them."""
    g = [row[:] for row in grid]
    order = []

    def go(r, c):
        if not is_land(g, r, c):
            return
        g[r][c] = 2
        order.append((r, c))
        for nr, nc in neighbours(r, c):
            go(nr, nc)

    go(r, c)
    return order


def bfs_rings(grid, r, c):
    """Cells in the order flood_bfs() marks them, with their ring (distance)."""
    g = [row[:] for row in grid]
    queue = deque([(r, c)])
    g[r][c] = 2
    ring = {(r, c): 0}
    order = [(r, c)]
    while queue:
        r, c = queue.popleft()
        for nr, nc in neighbours(r, c):
            if is_land(g, nr, nc):
                g[nr][nc] = 2
                ring[(nr, nc)] = ring[(r, c)] + 1
                order.append((nr, nc))
                queue.append((nr, nc))
    return order, ring


def scan_trace(grid):
    """The scan: for each island, the cell where the scan found it and its flood order.
    Also the land cells the scan passes that are already marked."""
    g = [row[:] for row in grid]
    islands, skipped = [], []
    for r in range(len(g)):
        for c in range(len(g[0])):
            if g[r][c] == 1:
                order = dfs_order(g, r, c)
                for rr, cc in order:
                    g[rr][cc] = 2
                islands.append(((r, c), order))
            elif g[r][c] == 2:
                skipped.append((r, c))
    return islands, skipped


def local_rule_starts(grid):
    """The wrong shortcut: a land cell is new if the cells above and to its left are water."""
    starts = []
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            up = r > 0 and grid[r - 1][c] == 1
            left = c > 0 and grid[r][c - 1] == 1
            if grid[r][c] == 1 and not up and not left:
                starts.append((r, c))
    return starts

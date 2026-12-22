"""Swim in Rising Water (LeetCode 778): every rung of the short, each a real solution.

An n by n grid holds the heights 0 to n * n - 1, each once. At minute t the water covers every
height up to t. Swim up, down, left or right over covered cells, in no time.
Return the first minute at which the top left and bottom right corners are connected.
"""
from heapq import heappop, heappush


def near(grid, cell):
    """The cells that touch this one, as (height, cell)."""
    r, c = cell
    found = []
    for nr, nc in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
        if 0 <= nr < len(grid) and 0 <= nc < len(grid):
            found.append((grid[nr][nc], (nr, nc)))
    return found


def flood(grid, minute):
    """Every cell you can swim to from the start at this minute."""
    start = (0, 0)
    if grid[0][0] > minute:
        return set()
    todo, wet = [start], {start}
    while todo:
        for height, cell in near(grid, todo.pop()):
            if height <= minute and cell not in wet:
                wet.add(cell)
                todo.append(cell)
    return wet


def can_cross(grid, minute):
    n = len(grid)
    return (n - 1, n - 1) in flood(grid, minute)


def swim_every_minute(grid):
    minute = 0
    while not can_cross(grid, minute):
        minute += 1
    return minute


def swim_by_halving(grid):
    low, high = 0, len(grid) ** 2 - 1
    while low < high:
        mid = (low + high) // 2
        if can_cross(grid, mid):
            high = mid
        else:
            low = mid + 1
    return low


def swim(grid):
    n = len(grid)
    start = (grid[0][0], (0, 0))
    edge, seen = [start], {start}
    minute = 0
    while edge:
        height, cell = heappop(edge)
        minute = max(minute, height)
        if cell == (n - 1, n - 1):
            return minute
        for item in near(grid, cell):
            if item not in seen:
                seen.add(item)
                heappush(edge, item)


def swim_by_joining(grid):
    n = len(grid)
    where = {grid[r][c]: (r, c) for r in range(n) for c in range(n)}
    parent = list(range(n * n))      # one pool per height

    def find(h):
        while parent[h] != h:
            parent[h] = parent[parent[h]]
            h = parent[h]
        return h

    for minute in range(n * n):
        for height, _ in near(grid, where[minute]):
            if height < minute:
                parent[find(height)] = find(minute)
        if find(grid[0][0]) == find(grid[-1][-1]):
            return minute


# ---------- helpers for the figures and tests (not shown on cards) ----------

def right_down_only(grid):
    """The watch-out card: a table that only looks right and down. Wrong from five by five up."""
    n, best = len(grid), {}
    for r in range(n):
        for c in range(n):
            before = [best[p] for p in ((r - 1, c), (r, c - 1)) if p in best]
            best[r, c] = max(grid[r][c], min(before, default=0))
    return best[n - 1, n - 1]


def halving_trace(grid):
    low, high, tries = 0, len(grid) ** 2 - 1, []
    while low < high:
        mid = (low + high) // 2
        ok = can_cross(grid, mid)
        tries.append((mid, ok))
        low, high = (low, mid) if ok else (mid + 1, high)
    return tries


def heap_trace(grid):
    """For each pop: (height, minute after it, heights pushed, the edge after it in order)."""
    n = len(grid)
    start = (grid[0][0], (0, 0))
    edge, seen, minute, steps = [start], {start}, 0, []
    while True:
        height, cell = heappop(edge)
        minute = max(minute, height)
        new = []
        if cell != (n - 1, n - 1):
            for item in near(grid, cell):
                if item not in seen:
                    seen.add(item)
                    heappush(edge, item)
                    new.append(item[0])
        steps.append((height, minute, sorted(new), sorted(h for h, _ in edge)))
        if cell == (n - 1, n - 1):
            return steps


def join_trace(grid, last):
    """The pools (sorted lists of heights) after each minute up to `last`."""
    where = {v: (r, c) for r, row in enumerate(grid) for c, v in enumerate(row)}
    pools, out = [], []
    for minute in range(last + 1):
        touch = {h for h, _ in near(grid, where[minute])}
        hit = [p for p in pools if touch & set(p)]
        pools = [p for p in pools if p not in hit] + [sorted(sum(hit, [minute]))]
        out.append(sorted(pools))
    return out


def simple_routes(n, chord_free=False):
    """Every corner to corner route that never repeats a cell. chord_free: no two of its cells
    touch unless they are neighbours on the route (any other route can be cut shorter)."""
    out = []

    def go(path, used):
        r, c = path[-1]
        if (r, c) == (n - 1, n - 1):
            out.append(list(path))
            return
        for q in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if not (0 <= q[0] < n and 0 <= q[1] < n) or q in used:
                continue
            if chord_free and any(abs(q[0] - a) + abs(q[1] - b) == 1 for a, b in path[:-1]):
                continue
            go(path + [q], used | {q})
    go([(0, 0)], {(0, 0)})
    return out


def winding(n):
    """0, 1, 2, ... along one route that winds through every cell, row by row (n odd ends at the corner).
    For even n the last row still ends the count, but the corner itself comes n - 1 earlier."""
    return [[r * n + (c if r % 2 == 0 else n - 1 - c) for c in range(n)] for r in range(n)]


def worst(n):
    """A grid whose answer is n * n - 1: the winding heights, with the far corner made the highest."""
    grid = winding(n)
    top = n * n - 1
    r, c = next((r, c) for r in range(n) for c in range(n) if grid[r][c] == top)
    grid[r][c], grid[-1][-1] = grid[-1][-1], top
    return grid

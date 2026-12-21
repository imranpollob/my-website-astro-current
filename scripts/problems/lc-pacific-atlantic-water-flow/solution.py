"""Pacific Atlantic Water Flow (LeetCode 417): every rung of the short, each a real solution.

Water in a cell flows to a neighbour (up, down, left, right) that is the same height or lower.
The Pacific touches the top and left edges, the Atlantic the bottom and right edges.
Return every cell [r, c] whose water can reach both oceans, in row order.
"""
from collections import deque


def near(h, r, c):
    for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
        if 0 <= a < len(h) and 0 <= b < len(h[0]):
            yield a, b


def reaches(h, r, c):
    """Rung 1 helper: follow the water downhill from (r, c). Returns (pacific, atlantic, cells seen)."""
    rows, cols = len(h), len(h[0])
    seen = {(r, c)}
    stack = [(r, c)]
    pac = atl = False
    while stack:
        x, y = stack.pop()
        if x == 0 or y == 0:
            pac = True
        if x == rows - 1 or y == cols - 1:
            atl = True
        for a, b in near(h, x, y):
            if (a, b) not in seen and h[a][b] <= h[x][y]:
                seen.add((a, b))
                stack.append((a, b))
    return pac, atl, len(seen)


def pacific_atlantic_brute(h):
    """Rung 1, the obvious way: search downhill from every cell."""
    out = []
    for r in range(len(h)):
        for c in range(len(h[0])):
            pac, atl, _ = reaches(h, r, c)
            if pac and atl:
                out.append([r, c])
    return out


def climb(h, seeds):
    seen = set(seeds)
    queue = deque(seeds)
    while queue:
        r, c = queue.popleft()
        for a, b in near(h, r, c):
            if (a, b) in seen:
                continue
            if h[a][b] >= h[r][c]:
                seen.add((a, b))
                queue.append((a, b))
    return seen


# Rung 2: flood uphill from each ocean's edge, keep the cells both floods reach.
def pacific_atlantic(h):
    m, n = len(h), len(h[0])
    top = [(0, c) for c in range(n)]
    left = [(r, 0) for r in range(m)]
    bottom = [(m - 1, c) for c in range(n)]
    right = [(r, n - 1) for r in range(m)]
    pac = climb(h, top + left)
    atl = climb(h, bottom + right)
    both = sorted(pac & atl)
    return [list(p) for p in both]


# ---------- the shortcut the "watch out" card warns about ----------
def climb_strict(h, seeds):
    """Bug: only step to a strictly higher neighbour, so flat ground blocks the flood."""
    seen = set(seeds)
    queue = deque(seeds)
    while queue:
        r, c = queue.popleft()
        for a, b in near(h, r, c):
            if (a, b) not in seen and h[a][b] > h[r][c]:
                seen.add((a, b))
                queue.append((a, b))
    return seen


def pacific_atlantic_strict(h):
    m, n = len(h), len(h[0])
    top = [(0, c) for c in range(n)]
    left = [(r, 0) for r in range(m)]
    bottom = [(m - 1, c) for c in range(n)]
    right = [(r, n - 1) for r in range(m)]
    return [list(p) for p in sorted(climb_strict(h, top + left) & climb_strict(h, bottom + right))]


# ---------- traces for the figures ----------
def climb_order(h, seeds):
    """Cells in the order climb() takes them from its queue, with each cell's ring number."""
    seen = set(seeds)
    queue = deque((s, 0) for s in seeds)
    order = []
    while queue:
        (r, c), d = queue.popleft()
        order.append(((r, c), d))
        for a, b in near(h, r, c):
            if (a, b) not in seen and h[a][b] >= h[r][c]:
                seen.add((a, b))
                queue.append(((a, b), d + 1))
    return order


def edge_seeds(h):
    m, n = len(h), len(h[0])
    pac = [(0, c) for c in range(n)] + [(r, 0) for r in range(1, m)]
    atl = [(m - 1, c) for c in range(n)] + [(r, n - 1) for r in range(m - 1)]
    return pac, atl


def reach_order(h, r, c):
    """Rung 1, for the figure: the cells the downhill search marks, in order, and the edges it touches."""
    rows, cols = len(h), len(h[0])
    seen = [(r, c)]
    stack = [(r, c)]
    touches = []
    while stack:
        x, y = stack.pop()
        if (x == 0 or y == 0) and "P" not in [t for _, t in touches]:
            touches.append(((x, y), "P"))
        if (x == rows - 1 or y == cols - 1) and "A" not in [t for _, t in touches]:
            touches.append(((x, y), "A"))
        for a, b in near(h, x, y):
            if (a, b) not in seen and h[a][b] <= h[x][y]:
                seen.append((a, b))
                stack.append((a, b))
    return seen, touches

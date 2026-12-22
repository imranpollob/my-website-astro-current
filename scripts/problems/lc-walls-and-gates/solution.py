"""Walls and Gates (LeetCode 286): write in every room the steps to its nearest gate.

A grid holds walls (-1), gates (0) and empty rooms (INF). Moves go up, down, left and right,
and never through a wall. A room no gate can reach keeps INF. The grid is changed in place.
"""
from collections import deque

WALL = -1
GATE = 0
INF = 2147483647


def around(r, c):
    return (r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)


def walkable(grid, r, c):
    inside = 0 <= r < len(grid) and 0 <= c < len(grid[0])
    return inside and grid[r][c] != WALL


# `log`, when given, collects each cell a search looks around from: the work the cost cards count.


# ---------- rung 1: every room searches for its own nearest gate ----------
def nearest_gate(grid, r, c, log=None):
    """Steps from (r, c) to the closest gate, spreading out one ring at a time."""
    seen = {(r, c)}
    ring = [(r, c)]
    steps = 0
    while ring:
        steps += 1
        next_ring = []
        for cell in ring:
            if log is not None:
                log.append(cell)
            for nr, nc in around(*cell):
                if not walkable(grid, nr, nc) or (nr, nc) in seen:
                    continue
                if grid[nr][nc] == GATE:
                    return steps
                seen.add((nr, nc))
                next_ring.append((nr, nc))
        ring = next_ring
    return INF


def fill_from_rooms(grid, log=None):
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == INF:
                row[c] = nearest_gate(grid, r, c, log)


# ---------- rung 2: every gate floods the grid on its own, each room keeps the smallest ----------
def flood_one_gate(grid, r, c, log=None):
    seen = {(r, c)}
    ring = [(r, c)]
    steps = 0
    while ring:
        steps += 1
        next_ring = []
        for cell in ring:
            if log is not None:
                log.append(cell)
            for nr, nc in around(*cell):
                if walkable(grid, nr, nc) and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    grid[nr][nc] = min(grid[nr][nc], steps)
                    next_ring.append((nr, nc))
        ring = next_ring


def fill_from_gates(grid, log=None):
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == GATE:
                flood_one_gate(grid, r, c, log)


# ---------- rung 3: every gate starts in one queue ----------
def is_room(grid, r, c):
    if 0 <= r < len(grid):
        if 0 <= c < len(grid[0]):
            return grid[r][c] == INF
    return False


def fill_rooms(grid):
    queue = deque()
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == GATE:
                queue.append((r, c))
    while queue:
        r, c = queue.popleft()
        for nr, nc in around(r, c):
            if is_room(grid, nr, nc):
                grid[nr][nc] = grid[r][c] + 1
                queue.append((nr, nc))


# ---------- the common bug: one gate at a time, and a filled room is never changed ----------
def fill_one_gate_at_a_time_bug(grid):
    gates = [(r, c) for r, row in enumerate(grid) for c, value in enumerate(row) if value == GATE]
    for gate in gates:
        queue = deque([gate])
        while queue:
            r, c = queue.popleft()
            for nr, nc in around(r, c):
                if is_room(grid, nr, nc):
                    grid[nr][nc] = grid[r][c] + 1
                    queue.append((nr, nc))


# ---------- traces the figures show ----------
def search_rings(grid, r, c):
    """The rings rung 1 spreads from room (r, c), up to the ring that touches a gate."""
    seen = {(r, c)}
    rings = [[(r, c)]]
    while rings[-1]:
        ring = []
        for cell in rings[-1]:
            for nr, nc in around(*cell):
                if walkable(grid, nr, nc) and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    ring.append((nr, nc))
        rings.append(ring)
        if any(grid[nr][nc] == GATE for nr, nc in ring):
            break
    return rings


def gate_floods(grid):
    """For rung 2: the grid after each gate's flood, in reading order of the gates."""
    work = [row[:] for row in grid]
    states = []
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == GATE:
                flood_one_gate(work, r, c)
                states.append([line[:] for line in work])
    return states


def rings_from_all_gates(grid):
    """For rung 3: [gates, cells at distance 1, cells at distance 2, ...] in queue order."""
    work = [row[:] for row in grid]
    ring = [(r, c) for r, row in enumerate(work) for c, value in enumerate(row) if value == GATE]
    rings = []
    while ring:
        rings.append(ring)
        following = []
        for r, c in ring:
            for nr, nc in around(r, c):
                if is_room(work, nr, nc):
                    work[nr][nc] = work[r][c] + 1
                    following.append((nr, nc))
        ring = following
    return rings

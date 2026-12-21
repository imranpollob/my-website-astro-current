"""Two ways to measure the largest four-connected island."""


def area_from(grid, start, seen, trace=None):
    rows, cols = len(grid), len(grid[0])
    todo = [start]
    seen.add(start)
    area = 0
    while todo:
        r, c = todo.pop()
        if trace is not None:
            trace.append((r, c))
        area += 1
        for nr, nc in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] and (nr, nc) not in seen:
                seen.add((nr, nc))
                todo.append((nr, nc))
    return area


def repeated(grid):
    """Measure the entire island afresh from every land cell."""
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c]:
                best = max(best, area_from(grid, (r, c), set()))
    return best


def max_area(grid):
    """Measure each island once, retaining marks across the scan."""
    seen = set()
    best = 0
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            if grid[r][c] and (r, c) not in seen:
                best = max(best, area_from(grid, (r, c), seen))
    return best

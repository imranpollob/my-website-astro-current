def safe(cols, col):
    row = len(cols)
    for r, c in enumerate(cols):
        same_col = c == col
        same_diag = abs(c - col) == row - r
        if same_col or same_diag:
            return False
    return True


def place(n, cols, out):
    if len(cols) == n:
        out.append(cols[:])
        return
    for col in range(n):
        if safe(cols, col):
            cols.append(col)  # choose
            place(n, cols, out)  # explore
            cols.pop()  # undo


def solve_queens(n):
    out = []
    place(n, [], out)
    return out


def pick(nums, rest, start, path, out):
    if rest == 0:
        out.append(path[:])
        return
    for i in range(start, len(nums)):
        x = nums[i]
        if x > rest:
            continue
        path.append(x)
        pick(nums, rest - x, i, path, out)
        path.pop()


def combo_sum(nums, target):
    out = []
    pick(nums, target, 0, [], out)
    return out


# ---------- traces for the figures (same search, with events) ----------

def queens_trace(n, stop_at_first=True):
    """Events of the search: ("place", row, col), ("reject", row, col), ("dead", row),
    ("undo", row, col) and ("found", cols). Stops at the first answer by default."""
    events, cols = [], []

    def go():
        if len(cols) == n:
            events.append(("found", tuple(cols)))
            return stop_at_first
        row = len(cols)
        for col in range(n):
            if not safe(cols, col):
                events.append(("reject", row, col))
                continue
            events.append(("place", row, col))
            cols.append(col)
            if go():
                return True
            cols.pop()
            events.append(("undo", row, col))
        events.append(("dead", row))
        return False

    go()
    return events


def count_checks(n):
    """How many squares the search tests with safe() to find every answer."""
    calls = [0]

    def go(cols):
        if len(cols) == n:
            return
        for col in range(n):
            calls[0] += 1
            if safe(cols, col):
                cols.append(col)
                go(cols)
                cols.pop()

    go([])
    return calls[0]


def combo_trace(nums, target):
    """Events of pick(): ("place", path), ("reject", path + [x]), ("found", path), ("undo", path)."""
    events, path = [], []

    def go(rest, start):
        if rest == 0:
            events.append(("found", tuple(path)))
            return
        for i in range(start, len(nums)):
            x = nums[i]
            if x > rest:
                events.append(("reject", tuple(path + [x])))
                continue
            path.append(x)
            events.append(("place", tuple(path)))
            go(rest - x, i)
            events.append(("undo", tuple(path)))
            path.pop()

    go(target, 0)
    return events

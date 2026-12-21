"""Word Search (LeetCode 79): every rung of the short, each a real solution.

Return True when `word` can be spelled by walking between cells that touch up,
down, left or right, using no cell twice.
"""
from collections import Counter

STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))  # right, down, left, up


def exist_all_paths(board, word):
    """The obvious way: write out every path of the right length, then compare."""
    m, n = len(board), len(board[0])

    def extend(path, text):
        if len(path) == len(word):
            return text == word
        r, c = path[-1]
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in path:
                if extend(path + [(nr, nc)], text + board[nr][nc]):
                    return True
        return False

    return any(extend([(r, c)], board[r][c]) for r in range(m) for c in range(n))


def exist_with_set(board, word):
    """Cut a path at the first wrong letter. A set remembers the cells in use."""
    m, n = len(board), len(board[0])
    used = set()

    def go(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < m and 0 <= c < n):
            return False
        if (r, c) in used or board[r][c] != word[i]:
            return False
        used.add((r, c))
        found = False
        for dr, dc in STEPS:
            if go(r + dr, c + dc, i + 1):
                found = True
                break
        used.remove((r, c))
        return found

    for r in range(m):
        for c in range(n):
            if go(r, c, 0):
                return True
    return False


def exist(board, word):
    m, n = len(board), len(board[0])

    def go(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < m and 0 <= c < n):
            return False
        if board[r][c] != word[i]:
            return False
        board[r][c] = "#"
        found = False
        for dr, dc in STEPS:
            if go(r + dr, c + dc, i + 1):
                found = True
                break
        board[r][c] = word[i]
        return found

    for r in range(m):
        for c in range(n):
            if go(r, c, 0):
                return True
    return False


def exist_with_check(board, word):
    """The watch-out card: count the letters first, then search."""
    have = Counter(ch for row in board for ch in row)
    for ch, need in Counter(word).items():
        if have[ch] < need:
            return False
    return exist(board, word)


def exist_no_restore(board, word):
    """The bug on the watch-out card: the mark is never taken back."""
    m, n = len(board), len(board[0])

    def go(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < m and 0 <= c < n):
            return False
        if board[r][c] != word[i]:
            return False
        board[r][c] = "#"
        found = False
        for dr, dc in STEPS:
            if go(r + dr, c + dc, i + 1):
                found = True
                break
        return found

    for r in range(m):
        for c in range(n):
            if go(r, c, 0):
                return True
    return False


# ---------- helpers for the figures and tests (not shown on cards) ----------


def count_paths(board, length):
    """How many paths of `length` cells the obvious way writes out (letters ignored)."""
    m, n = len(board), len(board[0])
    seen = set()

    def walk(r, c, left):
        if left == 1:
            return 1
        seen.add((r, c))
        total = 0
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in seen:
                total += walk(nr, nc, left - 1)
        seen.remove((r, c))
        return total

    return sum(walk(r, c, length) for r in range(m) for c in range(n))


def count_calls(board, word):
    """How many times `go` runs in exist_with_set / exist (the whole board, stopping when found)."""
    m, n = len(board), len(board[0])
    used = set()
    calls = 0

    def go(r, c, i):
        nonlocal calls
        calls += 1
        if i == len(word):
            return True
        if not (0 <= r < m and 0 <= c < n):
            return False
        if (r, c) in used or board[r][c] != word[i]:
            return False
        used.add((r, c))
        found = False
        for dr, dc in STEPS:
            if go(r + dr, c + dc, i + 1):
                found = True
                break
        used.remove((r, c))
        return found

    for r in range(m):
        for c in range(n):
            if go(r, c, 0):
                break
        else:
            continue
        break
    return calls


def trace(board, word):
    """Every event of the search, in order, for the walk animations.

    ("start", r, c)               a new starting cell is tried
    ("enter", r, c, i)            cell (r, c) matched letter i and is now in use
    ("reject", r, c, i, why)      a neighbour was refused: "edge", "used" or "letter"
    ("leave", r, c, i)            cell (r, c) is freed again (backing up)
    ("found",)                    the whole word was spelled
    """
    m, n = len(board), len(board[0])
    used = set()
    ev = []

    def go(r, c, i):
        if i == len(word):
            return True
        if not (0 <= r < m and 0 <= c < n):
            ev.append(("reject", r, c, i, "edge"))
            return False
        if (r, c) in used:
            ev.append(("reject", r, c, i, "used"))
            return False
        if board[r][c] != word[i]:
            ev.append(("reject", r, c, i, "letter"))
            return False
        used.add((r, c))
        ev.append(("enter", r, c, i))
        found = False
        for dr, dc in STEPS:
            if go(r + dr, c + dc, i + 1):
                found = True
                break
        if not found:
            used.remove((r, c))
            ev.append(("leave", r, c, i))
        return found

    for r in range(m):
        for c in range(n):
            if board[r][c] != word[0]:
                continue
            ev.append(("start", r, c))
            if go(r, c, 0):
                ev.append(("found",))
                return ev
    return ev


def count_steps(board, length, start=None):
    """Cells stepped onto by the obvious way: every partial path of 1 to `length` cells."""
    m, n = len(board), len(board[0])
    seen = set()

    def walk(r, c, left):
        total = 1
        if left > 1:
            seen.add((r, c))
            for dr, dc in STEPS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in seen:
                    total += walk(nr, nc, left - 1)
            seen.remove((r, c))
        return total

    cells = [start] if start else [(r, c) for r in range(m) for c in range(n)]
    return sum(walk(r, c, length) for r, c in cells)


def count_enters(board, word):
    """Cells stepped onto by exist (stops at the first success). A plain counter, no trace."""
    m, n = len(board), len(board[0])
    used = set()
    enters = 0

    def go(r, c, i):
        nonlocal enters
        if i == len(word):
            return True
        if not (0 <= r < m and 0 <= c < n) or (r, c) in used or board[r][c] != word[i]:
            return False
        enters += 1
        used.add((r, c))
        found = any(go(r + dr, c + dc, i + 1) for dr, dc in STEPS)
        used.remove((r, c))
        return found

    any(go(r, c, 0) for r in range(m) for c in range(n))
    return enters

def reach_paths(board, word):
    """All simple paths (lists of cells) that spell word. For tests."""
    m, n = len(board), len(board[0])
    out = []

    def go(path):
        if len(path) == len(word):
            out.append(list(path))
            return
        r, c = path[-1]
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n and (nr, nc) not in path and board[nr][nc] == word[len(path)]:
                path.append((nr, nc))
                go(path)
                path.pop()

    for r in range(m):
        for c in range(n):
            if board[r][c] == word[0]:
                go([(r, c)])
    return out


# A fixed 6 by 6 sample for the cost card: the word follows a real path for six letters, then goes wrong.
BIG_BOARD = ["ESZYCI", "DPYOPU", "MZGDPA", "MNTYYA", "WOIXZH", "SDKAAA"]
BIG_WORD = "AAHZYPAQHYOPRHL"

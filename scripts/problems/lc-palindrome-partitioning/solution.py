"""Palindrome Partitioning (LeetCode 131): every rung of the short, each a real solution.

Cut a string into pieces that each read the same forwards and backwards, and return
every way of doing it. A way is the list of pieces in order.
"""


def partition_every_way(s):
    """The obvious way: build all 2^(n-1) cut patterns, then check the pieces of each."""
    n = len(s)
    answers = []
    for mask in range(2 ** (n - 1)):
        pieces, start = [], 0
        for i in range(1, n):
            if mask & (1 << (i - 1)):
                pieces.append(s[start:i])
                start = i
        pieces.append(s[start:])
        if all(piece == piece[::-1] for piece in pieces):
            answers.append(pieces)
    return answers


def partition(s):
    """Cut only good pieces: check the piece first, then cut the rest the same way."""
    n = len(s)
    answers, path = [], []

    def cut(start):
        if start == n:
            answers.append(path[:])
            return
        for end in range(start + 1, n + 1):
            piece = s[start:end]
            if piece == piece[::-1]:
                path.append(piece)
                cut(end)
                path.pop()

    cut(0)
    return answers


def partition_table(s):
    """Same search, but each stretch is tested once, in a table, before it starts."""
    n = len(s)
    pal = [[False] * n for _ in range(n)]
    for size in range(1, n + 1):  # shortest stretches first
        for i in range(n - size + 1):
            j = i + size - 1
            ends = s[i] == s[j]
            inner = j - i < 2 or pal[i + 1][j - 1]
            pal[i][j] = ends and inner
    answers, path = [], []

    def cut(start):
        if start == n:
            answers.append(path[:])
            return
        for end in range(start + 1, n + 1):
            if pal[start][end - 1]:
                path.append(s[start:end])
                cut(end)
                path.pop()

    cut(0)
    return answers


# ---------- helpers for the figures and tests (not shown on cards) ----------

def partition_short_loop(s):
    """The bug on the watch-out card: the end stops one short of the last letter."""
    n = len(s)
    answers, path = [], []

    def cut(start):
        if start == n:
            answers.append(path[:])
            return
        for end in range(start + 1, n):
            piece = s[start:end]
            if piece == piece[::-1]:
                path.append(piece)
                cut(end)
                path.pop()

    cut(0)
    return answers


def walk_trace(s):
    """The events of partition(s), for the walk figures: (kind, path), where path is
    the tuple of pieces. place (the last piece passed), reject (it failed),
    found (the word is used up), undo (the last piece is taken back)."""
    n = len(s)
    events, path = [], []

    def cut(start):
        if start == n:
            events.append(("found", tuple(path)))
            return
        for end in range(start + 1, n + 1):
            piece = s[start:end]
            if piece == piece[::-1]:
                path.append(piece)
                events.append(("place", tuple(path)))
                cut(end)
                events.append(("undo", tuple(path)))
                path.pop()
            else:
                events.append(("reject", tuple(path + [piece])))

    cut(0)
    return events


def work(s):
    """Counts for the cost cards. every_way: (patterns, pieces looked at).
    search: (calls, tests, different stretches tested, answers)."""
    n = len(s)
    patterns = looked = 0
    for mask in range(2 ** (n - 1)):
        patterns += 1
        cuts = [0] + [i for i in range(1, n) if mask & (1 << (i - 1))] + [n]
        for a, b in zip(cuts, cuts[1:]):
            looked += 1
            if s[a:b] != s[a:b][::-1]:
                break
    calls = tests = 0
    seen = set()

    def cut(start):
        nonlocal calls, tests
        calls += 1
        if start == n:
            return
        for end in range(start + 1, n + 1):
            tests += 1
            seen.add((start, end))
            if s[start:end] == s[start:end][::-1]:
                cut(end)

    cut(0)
    return dict(patterns=patterns, looked=looked, calls=calls, tests=tests,
                stretches=len(seen), answers=len(partition(s)))


def first_pieces(s):
    """How many cut patterns start with each first piece."""
    n = len(s)
    return {s[:k]: 2 ** (n - 1 - k) if k < n else 1 for k in range(1, n + 1)}


def table_order(s):
    """(length, start, end, yes) for every stretch, shortest first, for the table figure."""
    n = len(s)
    return [(size, i, i + size - 1, s[i:i + size] == s[i:i + size][::-1])
            for size in range(1, n + 1) for i in range(n - size + 1)]

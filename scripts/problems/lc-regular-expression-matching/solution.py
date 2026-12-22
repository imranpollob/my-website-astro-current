"""Regular Expression Matching (LeetCode 10): every rung of the short, each a real solution.

Does pattern p cover the whole word s? "." fits any one letter. "*" means zero or more of
the character before it, so the short glues each star to that character: one piece.
"""
from itertools import product


def split_pieces(p):
    pieces = []
    for ch in p:
        if ch == "*":
            pieces[-1] += "*"
        else:
            pieces.append(ch)
    return pieces


def is_match_expand(s, p):
    """The obvious way: try every count for every star, and compare the plain patterns."""
    pieces = split_pieces(p)
    counts = [range(len(s) + 1) if piece.endswith("*") else [1] for piece in pieces]
    for take in product(*counts):
        plain = "".join(piece[0] * k for piece, k in zip(pieces, take))
        if len(plain) == len(s) and all(c in (ch, ".") for ch, c in zip(s, plain)):
            return True
    return False


def is_match_plain(s, p):
    """Plain recursion on the last piece: do the first i letters match the first j pieces?"""
    pieces = split_pieces(p)

    def match(i, j):
        if j == 0:
            return i == 0
        ch = pieces[j - 1][0]
        fits = i > 0 and ch in (s[i - 1], ".")
        if pieces[j - 1].endswith("*"):
            return match(i, j - 1) or (fits and match(i - 1, j))
        return fits and match(i - 1, j - 1)

    return match(len(s), len(pieces))


def is_match_memo(s, p):
    """The same recursion, saving each (i, j) answer the first time."""
    pieces = split_pieces(p)
    memo = {}

    def match(i, j):
        if j == 0:
            return i == 0
        if (i, j) not in memo:
            ch = pieces[j - 1][0]
            fits = i > 0 and ch in (s[i - 1], ".")
            if pieces[j - 1].endswith("*"):
                memo[(i, j)] = match(i, j - 1) or (fits and match(i - 1, j))
            else:
                memo[(i, j)] = fits and match(i - 1, j - 1)
        return memo[(i, j)]

    return match(len(s), len(pieces))


def is_match(s, p):
    pieces = split_pieces(p)
    m, n = len(s), len(pieces)
    dp = [[False] * (n + 1)
          for _ in range(m + 1)]
    dp[0][0] = True
    for i in range(m + 1):
        for j in range(1, n + 1):
            ch = pieces[j - 1][0]
            fits = i > 0 and ch in (s[i - 1], ".")
            if pieces[j - 1].endswith("*"):
                none = dp[i][j - 1]
                more = fits and dp[i - 1][j]
                dp[i][j] = none or more
            else:
                dp[i][j] = fits and dp[i - 1][j - 1]
    return dp[m][n]


def is_match_by_index(s, p):
    """The same grid without pieces: one column per character, so a star looks two cells left."""
    m, n = len(s), len(p)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for i in range(m + 1):
        for j in range(1, n + 1):
            if p[j - 1] == "*":
                fits = i > 0 and p[j - 2] in (s[i - 1], ".")
                dp[i][j] = dp[i][j - 2] or (fits and dp[i - 1][j])
            else:
                dp[i][j] = i > 0 and p[j - 1] in (s[i - 1], ".") and dp[i - 1][j - 1]
    return dp[m][n]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def is_match_greedy(s, p):
    """WRONG on purpose (the think first card): every star takes all it can and never gives back."""
    i = 0
    for piece in split_pieces(p):
        if piece.endswith("*"):
            while i < len(s) and piece[0] in (s[i], "."):
                i += 1
        elif i < len(s) and piece in (s[i], "."):
            i += 1
        else:
            return False
    return i == len(s)


def plain_patterns(s, p):
    """Every star-free pattern the obvious way builds, in the order it builds them."""
    pieces = split_pieces(p)
    counts = [range(len(s) + 1) if piece.endswith("*") else [1] for piece in pieces]
    return ["".join(piece[0] * k for piece, k in zip(pieces, take)) for take in product(*counts)]


def table(s, p, top_row=True):
    """The full grid. top_row=False is the bug on the watch out card: row 0 left at no."""
    pieces = split_pieces(p)
    m, n = len(s), len(pieces)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for i in range(0 if top_row else 1, m + 1):
        for j in range(1, n + 1):
            ch = pieces[j - 1][0]
            fits = i > 0 and ch in (s[i - 1], ".")
            if pieces[j - 1].endswith("*"):
                dp[i][j] = dp[i][j - 1] or (fits and dp[i - 1][j])
            else:
                dp[i][j] = fits and dp[i - 1][j - 1]
    return dp


def plain_trace(s, p):
    """The (i, j) questions the plain recursion asks, in order, with each answer."""
    pieces, log = split_pieces(p), []

    def match(i, j):
        k = len(log)
        log.append(None)
        if j == 0:
            r = i == 0
        else:
            ch = pieces[j - 1][0]
            fits = i > 0 and ch in (s[i - 1], ".")
            if pieces[j - 1].endswith("*"):
                r = match(i, j - 1) or (fits and match(i - 1, j))
            else:
                r = fits and match(i - 1, j - 1)
        log[k] = (i, j, r)
        return r

    match(len(s), len(pieces))
    return log


def memo_calls(s, p):
    """How many calls the memoised version makes, looked up ones included."""
    pieces, memo, calls = split_pieces(p), {}, [0]

    def match(i, j):
        calls[0] += 1
        if j == 0:
            return i == 0
        if (i, j) not in memo:
            ch = pieces[j - 1][0]
            fits = i > 0 and ch in (s[i - 1], ".")
            if pieces[j - 1].endswith("*"):
                memo[(i, j)] = match(i, j - 1) or (fits and match(i - 1, j))
            else:
                memo[(i, j)] = fits and match(i - 1, j - 1)
        return memo[(i, j)]

    match(len(s), len(pieces))
    return calls[0]


def plain_calls(s, p):
    """How many calls the plain recursion makes, counted without making them all."""
    pieces, memo = split_pieces(p), {}

    def go(i, j):                       # (answer, calls)
        if j == 0:
            return i == 0, 1
        if (i, j) not in memo:
            ch = pieces[j - 1][0]
            fits = i > 0 and ch in (s[i - 1], ".")
            if pieces[j - 1].endswith("*"):
                ans, calls = go(i, j - 1)
                if not ans and fits:
                    ans, more = go(i - 1, j)
                    calls += more
            else:
                ans, calls = go(i - 1, j - 1) if fits else (False, 0)
            memo[(i, j)] = ans, calls + 1
        return memo[(i, j)]

    return go(len(s), len(pieces))[1]


def walk_back(s, p):
    """From the last yes back to the first: (i, j, move) with move "none", "take" or "plain"."""
    pieces, dp = split_pieces(p), table(s, p)
    i, j, path = len(s), len(pieces), []
    assert dp[i][j]
    while j:
        if pieces[j - 1].endswith("*"):
            if dp[i][j - 1]:
                path.append((i, j, "none"))
                j -= 1
            else:
                path.append((i, j, "take"))
                i -= 1
        else:
            path.append((i, j, "plain"))
            i, j = i - 1, j - 1
    return path

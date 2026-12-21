"""Word Break (LeetCode 139): every rung of the short, each a real solution.

Return True when `s` can be cut into pieces that are all words of `wordDict`.
A word may be used any number of times, and every letter must be used.
"""


def word_break_greedy(s, wordDict):
    """The bug on the watch-out card: take the first word that fits, never go back. Wrong."""
    i = 0
    while i < len(s):
        for w in wordDict:
            if s.startswith(w, i):
                i += len(w)
                break
        else:
            return False
    return True


def word_break_plain(s, wordDict):
    def fits(i):
        if i == len(s):
            return True
        for w in wordDict:
            if s.startswith(w, i) and fits(i + len(w)):
                return True
        return False

    return fits(0)


def word_break_memo(s, wordDict):
    memo = {len(s): True}

    def fits(i):
        if i not in memo:
            memo[i] = False
            for w in wordDict:
                if s.startswith(w, i) and fits(i + len(w)):
                    memo[i] = True
                    break
        return memo[i]

    return fits(0)


def word_break(s, wordDict):
    n = len(s)
    can = [False] * n + [True]
    for i in range(n - 1, -1, -1):
        for w in wordDict:
            end = i + len(w)
            if s.startswith(w, i) and can[end]:
                can[i] = True
                break
    return can[0]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table_trace(s, wordDict):
    """The row, and for each start i (from the end back to 0) the words that fit there
    as (word, cell read, value of that cell), and the first word that made the cell true."""
    n = len(s)
    can = [False] * n + [True]
    steps = []
    for i in range(n - 1, -1, -1):
        reads, winner = [], None
        for w in wordDict:
            if s.startswith(w, i):
                reads.append((w, i + len(w), can[i + len(w)]))
                if winner is None and can[i + len(w)]:
                    winner = w
        if winner:
            can[i] = True
        steps.append((i, reads, winner, can[i]))
    return can, steps


def plain_calls(s, wordDict):
    """How many times the plain recursion is called for each start i, and the call tree
    as (id, parent id, start, result) in the order the calls are made."""
    count = [0] * (len(s) + 1)
    tree = []

    def fits(i, parent):
        count[i] += 1
        me = len(tree)
        tree.append([me, parent, i, None])
        res = i == len(s)
        if not res:
            for w in wordDict:
                if s.startswith(w, i) and fits(i + len(w), me):
                    res = True
                    break
        tree[me][3] = res
        return res

    fits(0, None)
    return count, [tuple(t) for t in tree]


def memo_calls(s, wordDict):
    """The same, for the memoised version: calls per start, and lookups answered from the memo."""
    n = len(s)
    memo = {n: True}
    count = [0] * (n + 1)
    memo_hits = [0] * (n + 1)

    def fits(i):
        count[i] += 1
        if i in memo:
            memo_hits[i] += 1
            return memo[i]
        memo[i] = False
        for w in wordDict:
            if s.startswith(w, i) and fits(i + len(w)):
                memo[i] = True
                break
        return memo[i]

    fits(0)
    return count, memo_hits


def count_calls_xs(k, words=("x", "xx")):
    """Calls the plain recursion makes on k x's then a z, counted by recurrence (no running it).
    Returns the total and how many times each start is asked."""
    s = "x" * k + "z"
    asked = [0] * (len(s) + 1)
    asked[0] = 1
    for i in range(len(s)):
        for w in words:
            if s.startswith(w, i):
                asked[i + len(w)] += asked[i]
    return sum(asked), asked


def greedy_path(s, wordDict):
    """The pieces the greedy bug takes, and the start where it gets stuck (None if it finishes)."""
    i, taken = 0, []
    while i < len(s):
        for w in wordDict:
            if s.startswith(w, i):
                taken.append(w)
                i += len(w)
                break
        else:
            return taken, i
    return taken, None

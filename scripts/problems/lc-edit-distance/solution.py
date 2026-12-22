"""Edit Distance (LeetCode 72): every rung of the short, each a real solution.

Return the fewest single letter edits (insert, delete or replace) that turn word1 into word2.
"""


def one_edit_away(word, letters):
    """Every word one insert, delete or replace away from `word`, using `letters`."""
    for i in range(len(word) + 1):
        for ch in letters:
            yield word[:i] + ch + word[i:]                # insert
    for i in range(len(word)):
        yield word[:i] + word[i + 1:]                     # delete
        for ch in letters:
            if ch != word[i]:
                yield word[:i] + ch + word[i + 1:]        # replace


def min_distance_search(word1, word2):
    """The obvious way: try every word one edit away, then two, and so on."""
    letters = sorted(set(word2))        # no other letter is ever worth writing
    seen, frontier, edits = {word1}, [word1], 0
    while word2 not in seen:
        nxt = []
        for word in frontier:
            for new in one_edit_away(word, letters):
                if new not in seen:
                    seen.add(new)
                    nxt.append(new)
        frontier, edits = nxt, edits + 1
    return edits


def min_distance_plain(word1, word2):
    """Plain recursion on the last letters of the first i and first j letters."""
    def edits(i, j):
        if i == 0:
            return j
        if j == 0:
            return i
        if word1[i - 1] == word2[j - 1]:
            return edits(i - 1, j - 1)
        insert = edits(i, j - 1)
        delete = edits(i - 1, j)
        replace = edits(i - 1, j - 1)
        return 1 + min(insert, delete, replace)

    return edits(len(word1), len(word2))


def min_distance_memo(word1, word2):
    """The same recursion, saving each (i, j) answer the first time."""
    memo = {}

    def edits(i, j):
        if i == 0:
            return j
        if j == 0:
            return i
        if (i, j) not in memo:
            if word1[i - 1] == word2[j - 1]:
                memo[(i, j)] = edits(i - 1, j - 1)
            else:
                memo[(i, j)] = 1 + min(edits(i, j - 1), edits(i - 1, j), edits(i - 1, j - 1))
        return memo[(i, j)]

    return edits(len(word1), len(word2))


def min_distance(word1, word2):
    m, n = len(word1), len(word2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    dp[0] = list(range(n + 1))
    for i in range(1, m + 1):
        dp[i][0] = i
        for j in range(1, n + 1):
            if word1[i - 1] == word2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(
                    dp[i - 1][j - 1],  # replace
                    dp[i - 1][j],      # delete
                    dp[i][j - 1])      # insert
    return dp[m][n]


def min_distance_rows(word1, word2):
    """Same table, but only the row above is kept: two rows of n + 1 cells."""
    up = list(range(len(word2) + 1))
    for i, ch in enumerate(word1, 1):
        row = [i]
        for j, other in enumerate(word2, 1):
            if ch == other:
                row.append(up[j - 1])
            else:
                row.append(1 + min(up[j - 1], up[j], row[j - 1]))
        up = row
    return up[-1]


# ---------- helpers for the figures and tests (not shown on cards) ----------

def table(word1, word2):
    """The full table, as the code on the code card builds it."""
    return [[min_distance_rows(word1[:i], word2[:j]) for j in range(len(word2) + 1)]
            for i in range(len(word1) + 1)]


def edit_path(word1, word2):
    """Walk back from the corner. Returns (i, j, op) from first letter to last.

    op is "keep", "replace", "delete" or "insert"; (i, j) is the cell the step ends on.
    """
    dp = table(word1, word2)
    i, j, path = len(word1), len(word2), []
    while i or j:
        if i and j and word1[i - 1] == word2[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            path.append((i, j, "keep"))
            i, j = i - 1, j - 1
        elif i and j and word1[i - 1] != word2[j - 1] and dp[i][j] == dp[i - 1][j - 1] + 1:
            path.append((i, j, "replace"))
            i, j = i - 1, j - 1
        elif i and dp[i][j] == dp[i - 1][j] + 1:
            path.append((i, j, "delete"))
            i -= 1
        else:
            assert j and dp[i][j] == dp[i][j - 1] + 1
            path.append((i, j, "insert"))
            j -= 1
    return path[::-1]


def apply_path(word1, word2, path):
    """Carry out the steps left to right. Returns the word after each real edit."""
    words, done, i = [], "", 0
    for _, j, op in path:
        if op == "keep":
            done, i = done + word1[i], i + 1
            continue
        if op == "replace":
            done, i = done + word2[j - 1], i + 1
        elif op == "delete":
            i += 1
        else:
            done += word2[j - 1]
        words.append(done + word1[i:])
    return words


def plain_calls(word1, word2):
    """How many times the plain recursion calls edits(i, j), for each (i, j)."""
    count = [[0] * (len(word2) + 1) for _ in range(len(word1) + 1)]

    def edits(i, j):
        count[i][j] += 1
        if i == 0:
            return j
        if j == 0:
            return i
        if word1[i - 1] == word2[j - 1]:
            return edits(i - 1, j - 1)
        return 1 + min(edits(i, j - 1), edits(i - 1, j), edits(i - 1, j - 1))

    edits(len(word1), len(word2))
    return count


def memo_calls(word1, word2):
    """How many calls the memoised version makes."""
    memo, calls = {}, [0]

    def edits(i, j):
        calls[0] += 1
        if i == 0:
            return j
        if j == 0:
            return i
        if (i, j) not in memo:
            if word1[i - 1] == word2[j - 1]:
                memo[(i, j)] = edits(i - 1, j - 1)
            else:
                memo[(i, j)] = 1 + min(edits(i, j - 1), edits(i - 1, j), edits(i - 1, j - 1))
        return memo[(i, j)]

    edits(len(word1), len(word2))
    return calls[0]


def mismatch_calls(m, n):
    """Calls the plain recursion makes when no letters match at all (the worst case)."""
    above = [1] * (n + 1)
    for _ in range(m):
        row = [1]
        for j in range(1, n + 1):
            row.append(1 + row[j - 1] + above[j] + above[j - 1])
        above = row
    return above[n]

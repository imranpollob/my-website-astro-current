"""LeetCode 212, Word Search II: every rung is its own function.

Rung 1  find_words_each   search the grid once per word (backtracking from every cell).
Rung 2  find_words_trie   put every word in one trie, then walk the grid and the trie together.
Rung 3  find_words        the same walk, but a found word is cleared and empty branches are trimmed.

A cell's letter is swapped for "#" while it is on the path, so the walk cannot use it twice.
Off the grid, letters.get gives None, and no trie node has a child for None or "#".

Everything below the marker line is a helper for the tests and the figures (not shown on the cards).
"""

STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def cells(board):
    letters = {}
    for r, row in enumerate(board):
        for c, ch in enumerate(row):
            letters[r, c] = ch
    return letters


# ---------- rung 1: one search per word ----------
def exist(board, word):
    letters = cells(board)

    def dfs(r, c, i):
        if i == len(word):
            return True
        if letters.get((r, c)) != word[i]:
            return False
        letters[r, c] = "#"
        hit = any(dfs(r + dr, c + dc, i + 1) for dr, dc in STEPS)
        letters[r, c] = word[i]
        return hit

    return any(dfs(r, c, 0) for r, c in letters)


def find_words_each(board, words):
    return [w for w in words if exist(board, w)]


# ---------- the trie ----------
class Node:
    def __init__(self):
        self.children = {}
        self.word = None


def insert(root, word):
    node = root
    for ch in word:
        if ch not in node.children:
            node.children[ch] = Node()
        node = node.children[ch]
    node.word = word


# ---------- rung 2: walk the grid and the trie together ----------
def find_words_trie(board, words):
    root = Node()
    for w in words:
        insert(root, w)
    letters = cells(board)
    found = []

    def dfs(r, c, parent):
        ch = letters.get((r, c))
        node = parent.children.get(ch)
        if node is None:
            return
        if node.word:
            found.append(node.word)
            node.word = None
        letters[r, c] = "#"
        for dr, dc in STEPS:
            dfs(r + dr, c + dc, node)
        letters[r, c] = ch

    for r, c in letters:
        dfs(r, c, root)
    return found


# ---------- rung 3: also trim branches with nothing left to find ----------
def find_words(board, words):
    root = Node()
    for w in words:
        insert(root, w)
    letters = cells(board)
    found = []

    def dfs(r, c, parent):
        ch = letters.get((r, c))
        node = parent.children.get(ch)
        if node is None:
            return
        if node.word:
            found.append(node.word)
            node.word = None
        letters[r, c] = "#"
        for dr, dc in STEPS:
            dfs(r + dr, c + dc, node)
        letters[r, c] = ch
        if not node.children:
            del parent.children[ch]

    for r, c in letters:
        dfs(r, c, root)
    return found


# ---------- helpers for the tests and the figures (not shown on the cards) ----------

RUNGS = [find_words_each, find_words_trie, find_words]


def find_words_no_clear(board, words):
    """The Watch out bug: the word is not cleared when found, so a word traced two ways is listed twice."""
    root = Node()
    for w in words:
        insert(root, w)
    letters = cells(board)
    found = []

    def dfs(r, c, parent):
        ch = letters.get((r, c))
        node = parent.children.get(ch)
        if node is None:
            return
        if node.word:
            found.append(node.word)
        letters[r, c] = "#"
        for dr, dc in STEPS:
            dfs(r + dr, c + dc, node)
        letters[r, c] = ch

    for r, c in letters:
        dfs(r, c, root)
    return found


def grid(rows):
    """["rope", "ktns"] -> [["r","o","p","e"], ["k","t","n","s"]]"""
    return [list(r) for r in rows]


def build(words):
    root = Node()
    for w in words:
        insert(root, w)
    return root


def prefixes(root):
    """Every node's start, in pre-order with sorted children (the root is the empty string)."""
    out = []

    def go(node, s):
        out.append(s)
        for ch in sorted(node.children):
            go(node.children[ch], s + ch)

    go(root, "")
    return out


def trace_each(board, word):
    """Rung 1 on one word, as events: ("enter", cell, i), ("miss", cell, i), ("back", cell, i), ("found", cell, i).

    A miss is an in-grid cell whose letter is not word[i]; ("used", cell, i) is a cell already on the path. Off-grid checks are not listed.
    Returns (events, found)."""
    letters = cells(board)
    ev = []

    def dfs(r, c, i):
        if i == len(word):
            return True
        if (r, c) not in letters:
            return False
        if letters[r, c] == "#":
            ev.append(("used", (r, c), i))
            return False
        if letters[r, c] != word[i]:
            ev.append(("miss", (r, c), i))
            return False
        ev.append(("enter", (r, c), i))
        if i == len(word) - 1:
            ev.append(("found", (r, c), i))
        letters[r, c] = "#"
        hit = any(dfs(r + dr, c + dc, i + 1) for dr, dc in STEPS)
        letters[r, c] = word[i]
        ev.append(("back", (r, c), i))
        return hit

    ok = any(dfs(r, c, 0) for r, c in letters)
    return ev, ok


def trace_trie(board, words, trim=True, clear=True):
    """The trie walk as events, each (kind, cell, start):
    ("miss", cell, start)   an in-grid cell whose letter has no child: `start` is the path plus that letter
    ("used", cell, start)   a cell already on the path; `start` is the path so far
    ("enter", cell, start)  the walk steps onto cell; `start` is the node it reached
    ("found", cell, word)
    ("back", cell, start)   the walk steps back off cell
    ("trim", cell, start)   the node `start` has no children left and is removed
    Off-grid checks are not listed. Returns (events, found)."""
    root = build(words)
    letters = cells(board)
    found, ev = [], []

    def dfs(r, c, parent, s):
        if (r, c) not in letters:
            return
        ch = letters[r, c]
        node = parent.children.get(ch)
        if ch == "#":
            ev.append(("used", (r, c), s))
            return
        if node is None:
            ev.append(("miss", (r, c), s + ch))
            return
        ev.append(("enter", (r, c), s + ch))
        if node.word:
            found.append(node.word)
            ev.append(("found", (r, c), node.word))
            if clear:
                node.word = None
        letters[r, c] = "#"
        for dr, dc in STEPS:
            dfs(r + dr, c + dc, node, s + ch)
        letters[r, c] = ch
        ev.append(("back", (r, c), s + ch))
        if trim and not node.children and node.word is None:
            del parent.children[ch]
            ev.append(("trim", (r, c), s + ch))

    for r, c in list(letters):
        dfs(r, c, root, "")
    return ev, found


def steps_each(board, words):
    """Rung 1: total cells entered (letter matched and added to the path), over all words."""
    total = 0
    for w in words:
        ev, _ = trace_each(board, w)
        total += sum(1 for e in ev if e[0] == "enter")
    return total


def steps_trie(board, words, trim=True):
    ev, _ = trace_trie(board, words, trim=trim)
    return sum(1 for e in ev if e[0] == "enter")


def all_paths_words(board, max_len):
    """Every string spelled by a path of 1..max_len distinct touching cells (an independent brute force)."""
    rows, cols = len(board), len(board[0])
    out = set()

    def go(r, c, s, seen):
        s += board[r][c]
        out.add(s)
        if len(s) == max_len:
            return
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen:
                go(nr, nc, s, seen | {(nr, nc)})

    for r in range(rows):
        for c in range(cols):
            go(r, c, "", {(r, c)})
    return out


def brute(board, words):
    spelled = all_paths_words(board, max((len(w) for w in words), default=0) or 1)
    return {w for w in words if w in spelled}


def count_paths(rows, cols, max_cells):
    """Number of paths of 1..max_cells distinct touching cells on a rows x cols grid, by length: [n1, n2, ...].

    A DFS with a bitmask; each path is counted once per direction (a path and its reverse are different walks)."""
    nbr = []
    for r in range(rows):
        for c in range(cols):
            nbr.append([(r + dr) * cols + c + dc for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= r + dr < rows and 0 <= c + dc < cols])
    counts = [0] * max_cells

    def go(v, mask, k):
        counts[k - 1] += 1
        if k == max_cells:
            return
        for u in nbr[v]:
            if not mask >> u & 1:
                go(u, mask | 1 << u, k + 1)

    for v in range(rows * cols):
        go(v, 1 << v, 1)
    return counts

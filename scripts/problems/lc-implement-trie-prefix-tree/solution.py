"""LeetCode 208, Implement Trie (Prefix Tree): every rung is its own class.

Rung 1  TrieList     a list of words; every call scans every word.
Rung 2  TrieSets     a set of words and a set of every start; calls are fast, inserts copy a lot.
Rung 3  Trie         one node per different start; every call takes one step per letter.

Everything below the marker line is a helper for the tests and the figures (not shown on the cards).
"""


class TrieList:
    def __init__(self):
        self.words = []

    def insert(self, word):
        self.words.append(word)

    def search(self, word):
        return word in self.words

    def startsWith(self, prefix):
        for w in self.words:
            if w.startswith(prefix):
                return True
        return False


class TrieSets:
    def __init__(self):
        self.words = set()
        self.starts = set()

    def insert(self, word):
        self.words.add(word)
        for i in range(1, len(word) + 1):
            self.starts.add(word[:i])

    def search(self, word):
        return word in self.words

    def startsWith(self, prefix):
        return prefix in self.starts


class Node:
    def __init__(self):
        self.children = {}
        self.end = False


class Trie:
    def __init__(self):
        self.root = Node()

    def insert(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = Node()
            node = node.children[ch]
        node.end = True

    def find(self, s):
        node = self.root
        for ch in s:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search(self, word):
        node = self.find(word)
        return node is not None and node.end

    def startsWith(self, prefix):
        return self.find(prefix) is not None


# ---------- helpers for the tests and the figures (not shown on the cards) ----------

RUNGS = [TrieList, TrieSets, Trie]


def run(cls, calls):
    """Run calls like ("insert", "seat") on a fresh object; return the answers of search and startsWith."""
    obj, out = cls(), []
    for name, arg in calls:
        r = getattr(obj, name)(arg)
        if name != "insert":
            out.append(r)
    return out


def count_nodes(trie):
    """Nodes below the root."""
    def go(node):
        return sum(1 + go(c) for c in node.children.values())
    return go(trie.root)


def prefixes(trie):
    """Every node's start, in pre-order with sorted children (the root is the empty string)."""
    out = []

    def go(node, word):
        out.append(word)
        for ch in sorted(node.children):
            go(node.children[ch], word + ch)

    go(trie.root, "")
    return out


def ends(trie):
    return [p for p in prefixes(trie) if trie.find(p).end]


def insert_trace(trie, word):
    """Insert word, and say for each letter whether its node was made or reused: [(start, "new"|"reuse"), ...]."""
    node, steps = trie.root, []
    for i, ch in enumerate(word):
        made = ch not in node.children
        steps.append((word[:i + 1], "new" if made else "reuse"))
        if made:
            node.children[ch] = Node()
        node = node.children[ch]
    marked_before = node.end
    node.end = True
    return steps, marked_before


def walk_trace(trie, s):
    """The starts a walk visits (the root first), and how it ends: "marked", "no mark" or "missing"."""
    node, seen = trie.root, [""]
    for ch in s:
        if ch not in node.children:
            return seen, "missing"
        node = node.children[ch]
        seen.append(seen[-1] + ch)
    return seen, "marked" if node.end else "no mark"


def list_scan(words, prefix):
    """The words TrieList.startsWith looks at, in order, with whether each begins with prefix."""
    seen = []
    for w in words:
        seen.append((w, w.startswith(prefix)))
        if w.startswith(prefix):
            break
    return seen


def starts_of(word):
    return [word[:i] for i in range(1, len(word) + 1)]


# ---------- the costs on the cards, at the real limits ----------
CALLS = 30_000          # at most this many calls in total
LETTERS = 2_000         # word and prefix length limit


def list_cost():
    """Worst workload for the list: half inserts, then half calls that scan every word."""
    words = CALLS // 2
    checks = words * (CALLS - words)
    return checks, checks * LETTERS


def sets_cost():
    """Worst workload for the sets: every call is an insert of a 2000 letter word."""
    per_word = sum(len(s) for s in starts_of("a" * LETTERS))
    return per_word, CALLS * per_word


def trie_cost():
    return CALLS * LETTERS


class TrieBuggy(Trie):
    """The Watch out bug: search forgets the mark, so a start looks like a word."""

    def search(self, word):
        node = self.find(word)
        return node is not None

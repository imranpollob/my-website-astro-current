"""LeetCode 211, Design Add and Search Words Data Structure: every rung is its own class.

Rung 1  WordList        a list of words; every search compares the pattern with every word.
Rung 2  WordDictionary  one node per different start; a dot tries every child.

Everything below the marker line is a helper for the tests and the figures (not shown on the cards).
"""


def fits(word, pattern):
    if len(word) != len(pattern):
        return False
    for a, b in zip(word, pattern):
        if b != "." and a != b:
            return False
    return True


class WordList:
    def __init__(self):
        self.words = []

    def addWord(self, word):
        self.words.append(word)

    def search(self, word):
        for w in self.words:
            if fits(w, word):
                return True
        return False


class Node:
    def __init__(self):
        self.children = {}
        self.end = False


def match(node, word):
    if not word:
        return node.end
    ch, rest = word[0], word[1:]
    if ch == ".":
        for kid in node.children.values():
            if match(kid, rest):
                return True
        return False
    kid = node.children.get(ch)
    if kid is None:
        return False
    return match(kid, rest)


class WordDictionary:
    def __init__(self):
        self.root = Node()

    def addWord(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = Node()
            node = node.children[ch]
        node.end = True

    def search(self, word):
        return match(self.root, word)


# ---------- helpers for the tests and the figures (not shown on the cards) ----------

RUNGS = [WordList, WordDictionary]


def run(cls, calls):
    """Run calls like ("addWord", "map") on a fresh object; return the answers of search."""
    obj, out = cls(), []
    for name, arg in calls:
        r = getattr(obj, name)(arg)
        if name == "search":
            out.append(r)
    return out


def count_nodes(trie):
    """Nodes below the root."""
    def go(node):
        return sum(1 + go(c) for c in node.children.values())
    return go(trie.root)


def starts(trie):
    """Every node's start, in pre-order with children in insertion order (the root is the empty string)."""
    out = []

    def go(node, word):
        out.append(word)
        for ch, kid in node.children.items():
            go(kid, word + ch)

    go(trie.root, "")
    return out


def find(trie, s):
    node = trie.root
    for ch in s:
        node = node.children.get(ch)
        if node is None:
            return None
    return node


def ends(trie):
    return [p for p in starts(trie) if find(trie, p).end]


def insert_trace(trie, word):
    """Add word, and say for each letter whether its node was made or reused: [(start, "new"|"reuse"), ...]."""
    node, steps = trie.root, []
    for i, ch in enumerate(word):
        made = ch not in node.children
        steps.append((word[:i + 1], "new" if made else "reuse"))
        if made:
            node.children[ch] = Node()
        node = node.children[ch]
    node.end = True
    return steps


def scan_trace(words, pattern):
    """What WordList.search looks at: for each word in order, the letters compared before it stops.

    Returns [(word, [(index, word letter, pattern letter, ok), ...], fits), ...], stopping at the first fit.
    """
    out = []
    for w in words:
        cmp, ok = [], True
        if len(w) != len(pattern):
            ok = False
        else:
            for i, (a, b) in enumerate(zip(w, pattern)):
                good = b == "." or a == b
                cmp.append((i, a, b, good))
                if not good:
                    ok = False
                    break
        out.append((w, cmp, ok))
        if ok:
            break
    return out


def walk_trace(trie, pattern):
    """The events of WordDictionary.search, in order, and its answer.

    ("enter", start, i)   the walk arrives at the node `start`; i letters of the pattern are used up
    ("dead", start, i)    at `start`, the letter pattern[i] has no child (back up)
    ("nomark", start, i)  the pattern is used up at `start`, but the node has no mark (back up)
    ("found", start, i)   the pattern is used up at a marked node (the answer is yes)
    """
    events = []

    def go(node, start, i):
        events.append(("enter", start, i))
        if i == len(pattern):
            events.append(("found" if node.end else "nomark", start, i))
            return node.end
        ch = pattern[i]
        if ch == ".":
            for c, kid in node.children.items():
                if go(kid, start + c, i + 1):
                    return True
            return False
        kid = node.children.get(ch)
        if kid is None:
            events.append(("dead", start, i))
            return False
        return go(kid, start + ch, i + 1)

    ans = go(trie.root, "", 0)
    return events, ans


# ---------- the costs on the cards, at the real limits ----------
STORED = 5_000         # words stored when the searches come (half of the ten thousand calls)
LETTERS = 25           # letters in a word
DOTS = 2               # dots in a search
ALPHABET = 26


def list_letter_checks(words, pattern):
    """Letters WordList.search compares: one per letter looked at, counting the mismatch."""
    n = 0
    for w in words:
        if len(w) != len(pattern):
            continue
        for a, b in zip(w, pattern):
            n += 1
            if b != "." and a != b:
                break
    return n


def list_worst():
    """Stored words that all agree with the pattern until its last letter, so every word costs 25 checks."""
    words = ["a" * (LETTERS - 1) + chr(98 + k % 25) for k in range(STORED)]
    pattern = "a" * LETTERS
    assert not any(fits(w, pattern) for w in words)
    return list_letter_checks(words, pattern)


def trie_calls(trie, pattern):
    calls = [0]

    def go(node, i):
        calls[0] += 1
        if i == len(pattern):
            return node.end
        ch = pattern[i]
        if ch == ".":
            return any(go(k, i + 1) for k in node.children.values())
        kid = node.children.get(ch)
        return kid is not None and go(kid, i + 1)

    go(trie.root, 0)
    return calls[0]


def trie_bound():
    """At most 26 live paths per dot: 1 call at the top, 26 after the first dot, 676 for every level after."""
    return 1 + ALPHABET + ALPHABET ** DOTS * (LETTERS - 1)


def trie_worst():
    """676 stored words that spread out over the first two letters; a pattern with a dot dot start that never ends well."""
    t = WordDictionary()
    letters = [chr(97 + k) for k in range(ALPHABET)]
    for x in letters:
        for y in letters:
            t.addWord(x + y + "a" * (LETTERS - 3))
    pattern = ".." + "a" * (LETTERS - 3) + "b"
    assert len(pattern) == LETTERS and not t.search(pattern)
    return trie_calls(t, pattern)

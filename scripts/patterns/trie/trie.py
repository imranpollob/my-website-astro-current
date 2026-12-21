class Node:
    def __init__(self):
        self.children = {}
        self.end = False


def insert(root, word):
    node = root
    for ch in word:
        if ch not in node.children:
            node.children[ch] = Node()
        node = node.children[ch]
    node.end = True


def walk(root, s):
    node = root
    for ch in s:
        if ch not in node.children:
            return None
        node = node.children[ch]
    return node


def search(root, word):
    node = walk(root, word)
    return node is not None and node.end


def starts_with(root, prefix):
    return walk(root, prefix) is not None


def complete(root, prefix):
    out = []
    node = walk(root, prefix)
    if node is not None:
        collect(node, prefix, out)
    return out


def collect(node, word, out):
    if node.end:
        out.append(word)
    for ch in sorted(node.children):
        child = node.children[ch]
        collect(child, word + ch, out)


# ---------- helpers for the figures and tests (not shown on the cards) ----------

WORDS = ["card", "care", "cart", "cat", "dog", "dot"]


def build(words=WORDS):
    root = Node()
    for w in words:
        insert(root, w)
    return root


def prefixes(root, word=""):
    """Every node's prefix, in pre-order with sorted children (the root is "")."""
    out = [word]
    for ch in sorted(root.children):
        out += prefixes(root.children[ch], word + ch)
    return out


def ends(root):
    return [p for p in prefixes(root) if walk(root, p).end]


def insert_trace(root, word):
    """Insert word, and say for each letter whether its node was made or reused."""
    node, steps = root, []
    for i, ch in enumerate(word):
        made = ch not in node.children
        steps.append((word[:i + 1], "new" if made else "reuse"))
        if made:
            node.children[ch] = Node()
        node = node.children[ch]
    node.end = True
    return steps


def walk_trace(root, s):
    """The prefixes a walk visits, and how it ends: 'word', 'no mark' or 'missing'."""
    node, seen = root, [""]
    for ch in s:
        if ch not in node.children:
            return seen, "missing"
        node = node.children[ch]
        seen.append(seen[-1] + ch)
    return seen, "word" if node.end else "no mark"


def collect_trace(root, prefix):
    """The nodes collect visits below the prefix node, in order, and the words it appends."""
    visits, words = [], []

    def go(node, word):
        visits.append(word)
        if node.end:
            words.append(word)
        for ch in sorted(node.children):
            go(node.children[ch], word + ch)

    go(walk(root, prefix), prefix)
    return visits, words


def longest_common_prefix(words):
    """Walk down while the node has one child and no word ends there."""
    if not words:
        return ""
    root = build(words)
    node, out = root, ""
    while len(node.children) == 1 and not node.end:
        ch = next(iter(node.children))
        out += ch
        node = node.children[ch]
    return out

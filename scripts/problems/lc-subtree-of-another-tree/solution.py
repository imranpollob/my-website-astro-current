class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 1: the obvious way. Write both trees out as lists, then look for the small list inside the big one ----------

def write_out(node, out):
    if node is None:
        out.append(None)
        return
    out.append(node.val)
    write_out(node.left, out)
    write_out(node.right, out)


def find_run(big, small):
    for i in range(len(big) - len(small) + 1):
        if big[i:i + len(small)] == small:
            return True
    return False


def is_subtree_lists(root, sub):
    a, b = [], []
    write_out(root, a)
    write_out(sub, b)
    return find_run(a, b)


# ---------- Rung 2: ask at every node whether the tree there is the same as the small tree ----------

def is_same(p, q):
    if p is None and q is None:
        return True
    if p is None or q is None:
        return False
    if p.val != q.val:
        return False
    return (is_same(p.left, q.left) and
            is_same(p.right, q.right))


def is_subtree(root, sub):
    if root is None:
        return False
    if is_same(root, sub):
        return True
    return (is_subtree(root.left, sub) or
            is_subtree(root.right, sub))


# ---------- Rung 3: count the nodes below each spot, and compare only where the count matches ----------

def size(node):
    if node is None:
        return 0
    return 1 + size(node.left) + size(node.right)


def is_subtree_sized(root, sub):
    k = size(sub)

    def go(n):
        if n is None:
            return 0, False
        cl, fl = go(n.left)
        cr, fr = go(n.right)
        count = cl + cr + 1
        hit = count == k and is_same(n, sub)
        return count, hit or fl or fr

    return go(root)[1]


# ---------- Not a rung: the lists written as joined text, with no marker before a number. Wrong ----------

def is_subtree_text_no_marker(root, sub):
    a, b = [], []
    write_out(root, a)
    write_out(sub, b)
    ta = ",".join("#" if v is None else str(v) for v in a)
    tb = ",".join("#" if v is None else str(v) for v in b)
    return tb in ta


# ---------- Helpers for the tests and the figures ----------

def build(spec):
    """A tree from LeetCode's level order list, with None for an empty spot. [] gives None."""
    if not spec or spec[0] is None:
        return None
    root = Node(spec[0])
    queue = [root]
    i = 1
    while queue and i < len(spec):
        node = queue.pop(0)
        if i < len(spec) and spec[i] is not None:
            node.left = Node(spec[i])
            queue.append(node.left)
        i += 1
        if i < len(spec) and spec[i] is not None:
            node.right = Node(spec[i])
            queue.append(node.right)
        i += 1
    return root


def to_tuple(node):
    """A nested tuple (val, left, right), None for an empty spot. An independent oracle for the trees."""
    if node is None:
        return None
    return (node.val, to_tuple(node.left), to_tuple(node.right))


def all_nodes(node):
    if node is None:
        return []
    return [node] + all_nodes(node.left) + all_nodes(node.right)


def height(node):
    return 0 if node is None else 1 + max(height(node.left), height(node.right))


def paths_of(node, path=""):
    """Every node of the tree by its path, "" for the root, then L or R per step down. Preorder."""
    if node is None:
        return []
    return [(path, node)] + paths_of(node.left, path + "L") + paths_of(node.right, path + "R")


# ---------- Work counters: each mirrors its rung line for line and counts what the rung does ----------

def work_lists(root, sub):
    """Rung 1. Returns (answer, entries in the big list, entries in the small list, starts tried, entry checks)."""
    a, b = [], []
    write_out(root, a)
    write_out(sub, b)
    starts = checks = 0
    found = False
    for i in range(len(a) - len(b) + 1):
        starts += 1
        ok = True
        for j in range(len(b)):
            checks += 1
            if a[i + j] != b[j]:
                ok = False
                break
        if ok:
            found = True
            break
    return found, len(a), len(b), starts, checks


def work_each(root, sub):
    """Rung 2. Returns (answer, spots visited, is_same calls made, node pairs looked at inside them)."""
    spots = calls = pairs = 0

    def same(p, q):
        nonlocal calls, pairs
        calls += 1
        if p is None and q is None:
            return True
        if p is None or q is None:
            return False
        pairs += 1
        if p.val != q.val:
            return False
        return same(p.left, q.left) and same(p.right, q.right)

    def go(n):
        nonlocal spots
        spots += 1
        if n is None:
            return False
        if same(n, sub):
            return True
        return go(n.left) or go(n.right)

    ok = go(root)
    return ok, spots, calls, pairs


def work_sized(root, sub):
    """Rung 3. Returns (answer, spots visited, spots compared, is_same calls made, node pairs looked at)."""
    spots = compared = calls = pairs = 0

    def same(p, q):
        nonlocal calls, pairs
        calls += 1
        if p is None and q is None:
            return True
        if p is None or q is None:
            return False
        pairs += 1
        if p.val != q.val:
            return False
        return same(p.left, q.left) and same(p.right, q.right)

    k = size(sub)

    def go(n):
        nonlocal spots, compared
        spots += 1
        if n is None:
            return 0, False
        cl, fl = go(n.left)
        cr, fr = go(n.right)
        count = cl + cr + 1
        if count == k:
            compared += 1
            hit = same(n, sub)
        else:
            hit = False
        return count, hit or fl or fr

    return go(root)[1], spots, compared, calls, pairs


# ---------- Traces for the figures (same logic, recording what happens) ----------

def trace_pairs(p, q):
    """What is_same does, in order. ("call", path, pv, qv) when a call starts (None for an empty spot),
    ("return", path, pv, qv, result) when it ends. The path is "" for the roots, then L or R per step down."""
    events = []

    def go(p, q, path):
        pv = None if p is None else p.val
        qv = None if q is None else q.val
        events.append(("call", path, pv, qv))
        if p is None and q is None:
            res = True
        elif p is None or q is None:
            res = False
        elif p.val != q.val:
            res = False
        else:
            res = go(p.left, q.left, path + "L") and go(p.right, q.right, path + "R")
        events.append(("return", path, pv, qv, res))
        return res

    return go(p, q, ""), events


def trace_sweep(root, sub):
    """What is_subtree does, in order. ("visit", path, val, same) for each real node asked, ("empty", path) for an
    empty spot. The path is where the node sits in the big tree. Stops at the first yes, like the `or` does."""
    events = []

    def go(n, path):
        if n is None:
            events.append(("empty", path))
            return False
        ok = is_same(n, sub)
        events.append(("visit", path, n.val, ok))
        if ok:
            return True
        return go(n.left, path + "L") or go(n.right, path + "R")

    return go(root, ""), events


def trace_sized(root, sub):
    """What is_subtree_sized does, in order. ("count", path, val, count, compared, same) when a node's count is known,
    children first. compared is True when the count equals k; same is the is_same answer, or None when not asked."""
    events = []
    k = size(sub)

    def go(n, path):
        if n is None:
            return 0, False
        cl, fl = go(n.left, path + "L")
        cr, fr = go(n.right, path + "R")
        count = cl + cr + 1
        if count == k:
            hit = is_same(n, sub)
            events.append(("count", path, n.val, count, True, hit))
        else:
            hit = False
            events.append(("count", path, n.val, count, False, None))
        return count, hit or fl or fr

    return go(root, "")[1], events


def trace_find_run(big, small):
    """What find_run does, in order. ("start", i, entries_matched, ok): one per start tried, until the first yes.
    entries_matched counts the entries that agreed before the first difference (all of them when ok)."""
    events = []
    for i in range(len(big) - len(small) + 1):
        m = 0
        while m < len(small) and big[i + m] == small[m]:
            m += 1
        ok = m == len(small)
        events.append(("start", i, m, ok))
        if ok:
            return True, events
    return False, events

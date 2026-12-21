"""LeetCode 105, Construct Binary Tree from Preorder and Inorder Traversal: every rung as its own function.

You get the pre-order list and the in-order list of one binary tree whose numbers are all different.
Rebuild the tree.

    build_tree_slices      rung 1: first pre-order number is the root; search for it in the in-order list;
                           cut both lists in three and ask again on each half (slices and list.index)
    build_tree             rung 2: write down every number's in-order place once (a dict), pass a window
                           (lo, hi) of the in-order list down, and take roots from pre-order one by one
    build_tree_wrong_order NOT a rung: rung 2 with the two build lines swapped, the right side first. It crashes
                           (or builds a wrong tree) as soon as a node has both a left and a right side.
"""


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 1: the plain way. Search for the root, cut both lists, ask again ----------

def build_tree_slices(preorder, inorder):
    if not preorder:
        return None
    root = Node(preorder[0])
    k = inorder.index(root.val)
    root.left = build_tree_slices(preorder[1:k + 1], inorder[:k])
    root.right = build_tree_slices(preorder[k + 1:], inorder[k + 1:])
    return root


# ---------- Rung 2: look places up in a table, pass a window down, take roots in pre-order ----------

def build_tree(preorder, inorder):
    where = {}
    for i, v in enumerate(inorder):
        where[v] = i
    roots = iter(preorder)

    def build(lo, hi):
        if lo == hi:
            return None
        node = Node(next(roots))
        mid = where[node.val]
        node.left = build(lo, mid)
        node.right = build(mid + 1, hi)
        return node

    return build(0, len(inorder))


# ---------- Not a rung: the Watch out bug. The right side is built first ----------

def build_tree_wrong_order(preorder, inorder):
    where = {}
    for i, v in enumerate(inorder):
        where[v] = i
    roots = iter(preorder)

    def build(lo, hi):
        if lo == hi:
            return None
        node = Node(next(roots))
        mid = where[node.val]
        node.right = build(mid + 1, hi)
        node.left = build(lo, mid)
        return node

    return build(0, len(inorder))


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
    """A nested tuple (val, left, right), None for an empty spot. Iterative, so a long line is fine."""
    if node is None:
        return None
    out = {}
    stack = [(node, False)]
    while stack:
        n, done = stack.pop()
        if n is None:
            continue
        if not done:
            stack.append((n, True))
            stack.append((n.right, False))
            stack.append((n.left, False))
        else:
            out[id(n)] = (n.val, out.get(id(n.left)), out.get(id(n.right)))
    return out[id(node)]


def as_paths(node, path=""):
    """{path: value}, the path being "" for the root and then L or R per step down."""
    if node is None:
        return {}
    d = {path: node.val}
    d.update(as_paths(node.left, path + "L"))
    d.update(as_paths(node.right, path + "R"))
    return d


def preorder_of(root):
    """The pre-order list: the node, then the whole left side, then the whole right side. Iterative."""
    out, stack = [], [root] if root else []
    while stack:
        n = stack.pop()
        out.append(n.val)
        if n.right:
            stack.append(n.right)
        if n.left:
            stack.append(n.left)
    return out


def inorder_of(root):
    """The in-order list: the whole left side, then the node, then the whole right side. Iterative."""
    out, stack, n = [], [], root
    while stack or n:
        while n:
            stack.append(n)
            n = n.left
        n = stack.pop()
        out.append(n.val)
        n = n.right
    return out


def size(node):
    return len(preorder_of(node))


def height(node):
    """Number of nodes on the longest path from the root down. Iterative."""
    best, stack = 0, [(node, 1)] if node else []
    while stack:
        n, d = stack.pop()
        best = max(best, d)
        for c in (n.left, n.right):
            if c:
                stack.append((c, d + 1))
    return best


def slices_search_steps(preorder, inorder):
    """Total looks made by list.index in build_tree_slices: finding a number at place k takes k + 1 looks."""
    if not preorder:
        return 0
    k = inorder.index(preorder[0])
    return (k + 1) + slices_search_steps(preorder[1:k + 1], inorder[:k]) + slices_search_steps(preorder[k + 1:], inorder[k + 1:])


def slices_copied(preorder, inorder):
    """Total numbers copied by the four slices in build_tree_slices: a call on m numbers copies m - 1 from each list."""
    if not preorder:
        return 0
    k = inorder.index(preorder[0])
    return 2 * (len(preorder) - 1) + slices_copied(preorder[1:k + 1], inorder[:k]) + slices_copied(preorder[k + 1:], inorder[k + 1:])


def trace_slices(preorder, inorder):
    """What build_tree_slices does, in call order. Absolute places are given as half open windows:
    ("call", path, (plo, phi), (ilo, ihi)) when a call starts on preorder[plo:phi] and inorder[ilo:ihi];
    ("empty", path) when it gets empty lists;
    ("root", path, val, k, looks) when it has found the root at absolute in-order place k after `looks` looks;
    ("return", path, val) when the call ends."""
    events = []

    def go(plo, phi, ilo, ihi, path):
        events.append(("call", path, (plo, phi), (ilo, ihi)))
        if plo == phi:
            events.append(("empty", path))
            return
        root = preorder[plo]
        k = inorder[ilo:ihi].index(root)
        events.append(("root", path, root, ilo + k, k + 1))
        go(plo + 1, plo + 1 + k, ilo, ilo + k, path + "L")
        go(plo + 1 + k, phi, ilo + k + 1, ihi, path + "R")
        events.append(("return", path, root))

    go(0, len(preorder), 0, len(inorder), "")
    return events


def trace_window(preorder, inorder):
    """What build_tree does, in call order, for the window (lo, hi) of the in-order list.
    ("call", path, lo, hi, taken) when a call starts, `taken` roots having been read from pre-order so far;
    ("empty", path) when lo == hi;
    ("root", path, val, mid, taken) when it reads the next root (pre-order place taken - 1) and looks up its place mid;
    ("return", path, val) when the call ends."""
    where = {v: i for i, v in enumerate(inorder)}
    events = []
    taken = [0]

    def go(lo, hi, path):
        events.append(("call", path, lo, hi, taken[0]))
        if lo == hi:
            events.append(("empty", path))
            return
        val = preorder[taken[0]]
        taken[0] += 1
        mid = where[val]
        events.append(("root", path, val, mid, taken[0]))
        go(lo, mid, path + "L")
        go(mid + 1, hi, path + "R")
        events.append(("return", path, val))

    go(0, len(inorder), "")
    return events

class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 1: the obvious way. Write each tree out as a list, a dash for every empty spot ----------

def write_out(node, out):
    if node is None:
        out.append(None)
        return
    out.append(node.val)
    write_out(node.left, out)
    write_out(node.right, out)


def is_same_lists(p, q):
    a, b = [], []
    write_out(p, a)
    write_out(q, b)
    return a == b


# ---------- Not a rung: the lists with no dash for empty spots. Wrong on trees of different shape ----------

def write_out_no_dashes(node, out):
    if node is None:
        return
    out.append(node.val)
    write_out_no_dashes(node.left, out)
    write_out_no_dashes(node.right, out)


def is_same_no_dashes(p, q):
    a, b = [], []
    write_out_no_dashes(p, a)
    write_out_no_dashes(q, b)
    return a == b


# ---------- Rung 2: walk both trees together and stop at the first difference ----------

def is_same(p, q):
    if p is None and q is None:
        return True
    if p is None or q is None:
        return False
    if p.val != q.val:
        return False
    return (is_same(p.left, q.left) and
            is_same(p.right, q.right))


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
    """A nested tuple (val, left, right), None for an empty spot. Used as an independent oracle."""
    if node is None:
        return None
    return (node.val, to_tuple(node.left), to_tuple(node.right))


def size(node):
    return 0 if node is None else 1 + size(node.left) + size(node.right)


def height(node):
    return 0 if node is None else 1 + max(height(node.left), height(node.right))


def trace_pairs(p, q):
    """What is_same does, in order. ("call", path, pv, qv) when a call starts (None for an empty spot),
    ("return", path, pv, qv, result) when it ends. The path is "" for the roots, then L or R per step down.
    Mirrors is_same line for line, including the early exit of and."""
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


def trace_write(node):
    """The visits of write_out, in order: ("node", val) or ("empty", parent val, "L" or "R")."""
    events = []

    def go(n, parent, side):
        if n is None:
            events.append(("empty", parent, side))
            return
        events.append(("node", n.val))
        go(n.left, n.val, "L")
        go(n.right, n.val, "R")

    go(node, None, None)
    return events

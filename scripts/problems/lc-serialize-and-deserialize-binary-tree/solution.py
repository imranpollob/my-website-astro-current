from collections import deque


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 1: the obvious way. Number every spot row by row, root 1, children 2k and 2k+1 ----------

def serialize_spots(root):
    spots = {}

    def place(node, k):
        if node is None:
            return
        spots[k] = node.val
        place(node.left, 2 * k)
        place(node.right, 2 * k + 1)

    place(root, 1)
    last = max(spots, default=0)
    return ",".join(str(spots[k]) if k in spots else "#" for k in range(1, last + 1))


def deserialize_spots(data):
    vals = data.split(",") if data else []

    def make(k):
        if k > len(vals) or vals[k - 1] == "#":
            return None
        node = Node(int(vals[k - 1]))
        node.left = make(2 * k)
        node.right = make(2 * k + 1)
        return node

    return make(1)


# ---------- Rung 2: node, then its left side, then its right side. One mark per empty spot ----------

def serialize(root):
    out = []
    def write(node):
        if node is None:
            out.append("#")
            return
        out.append(str(node.val))
        write(node.left)
        write(node.right)
    write(root)
    return ",".join(out)


def deserialize(data):
    vals = iter(data.split(","))
    def read():
        v = next(vals)
        if v == "#":
            return None
        node = Node(int(v))
        node.left = read()
        node.right = read()
        return node
    return read()


# ---------- Rung 2b: the same order with our own stack, for trees too deep for the call stack ----------

def serialize_stack(root):
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        if node is None:
            out.append("#")
            continue
        out.append(str(node.val))
        stack.append(node.right)
        stack.append(node.left)
    return ",".join(out)


def deserialize_stack(data):
    """A stack of open spots, each (parent, side). A number fills the top spot and opens two; a mark closes one."""
    holder = Node(None)
    open_spots = [(holder, "left")]
    for v in data.split(","):
        parent, side = open_spots.pop()
        if v == "#":
            continue
        node = Node(int(v))
        setattr(parent, side, node)
        open_spots.append((node, "right"))
        open_spots.append((node, "left"))
    return holder.left


# ---------- Another way: level by level with a queue, LeetCode's own format ----------

def serialize_levels(root):
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append("#")
            continue
        out.append(str(node.val))
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] == "#":
        out.pop()
    return ",".join(out)


def deserialize_levels(data):
    vals = data.split(",") if data else []
    if not vals:
        return None
    root = Node(int(vals[0]))
    queue = deque([root])
    i = 1
    while queue and i < len(vals):
        node = queue.popleft()
        for side in ("left", "right"):
            if i < len(vals) and vals[i] != "#":
                child = Node(int(vals[i]))
                setattr(node, side, child)
                queue.append(child)
            i += 1
    return root


# ---------- Helpers for the tests and the figures ----------

def build(spec):
    """A tree from LeetCode's level order list, with None for an empty spot. [] gives None."""
    if not spec or spec[0] is None:
        return None
    root = Node(spec[0])
    queue = deque([root])
    i = 1
    while queue and i < len(spec):
        node = queue.popleft()
        if i < len(spec) and spec[i] is not None:
            node.left = Node(spec[i])
            queue.append(node.left)
        i += 1
        if i < len(spec) and spec[i] is not None:
            node.right = Node(spec[i])
            queue.append(node.right)
        i += 1
    return root


def from_paths(tree):
    """A tree from a dict of path -> value, where the path is "" for the root, then L or R per step down."""
    if "" not in tree:
        return None
    nodes = {p: Node(v) for p, v in tree.items()}
    for p, n in nodes.items():
        n.left = nodes.get(p + "L")
        n.right = nodes.get(p + "R")
    return nodes[""]


def shape(node):
    """The tree as a tuple of (path, value) pairs in sorted order. Iterative, so deep trees work. Used as the oracle."""
    out, stack = [], [(node, "")]
    while stack:
        n, p = stack.pop()
        if n is None:
            continue
        out.append((p, n.val))
        stack.append((n.left, p + "L"))
        stack.append((n.right, p + "R"))
    return tuple(sorted(out))


def size(node):
    return len(shape(node))


def trace_write(node):
    """What serialize's write does, in order: ("node", path, val) or ("empty", path)."""
    events = []

    def go(n, path):
        if n is None:
            events.append(("empty", path))
            return
        events.append(("node", path, n.val))
        go(n.left, path + "L")
        go(n.right, path + "R")

    go(node, "")
    return events


def trace_read(data):
    """What deserialize's read does, in order. ("call", path, token index) when a read starts,
    ("return", path, token index) when it ends. Mirrors deserialize line for line."""
    vals = data.split(",")
    events = []
    pos = [0]

    def go(path):
        i = pos[0]
        events.append(("call", path, i))
        v = vals[i]
        pos[0] += 1
        if v == "#":
            events.append(("return", path, i))
            return None
        node = Node(int(v))
        node.left = go(path + "L")
        node.right = go(path + "R")
        events.append(("return", path, i))
        return node

    root = go("")
    return root, events


def open_counts(data):
    """How many spots are still open after each entry is read, starting from one: the root's spot."""
    left, out = 1, []
    for v in data.split(","):
        left += -1 if v == "#" else 1
        out.append(left)
    return out

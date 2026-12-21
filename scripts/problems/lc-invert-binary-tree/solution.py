class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 0: the shortcut that is not enough (shown, not a solution) ----------

def invert_top_only(root):
    if not root:
        return None
    root.left, root.right = root.right, root.left
    return root


# ---------- Rung 1: build a mirrored copy from new nodes ----------

def invert_copy(root):
    if not root:
        return None
    return Node(root.val, invert_copy(root.right), invert_copy(root.left))


# ---------- Rung 2: swap the two sides of every node, in place ----------

def invert_tree(root):
    if not root:
        return None
    left = invert_tree(root.left)
    right = invert_tree(root.right)
    root.left = right
    root.right = left
    return root


# ---------- Rung 3: the same job with a stack of your own ----------

def invert_stack(root):
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        node.left, node.right = node.right, node.left
        if node.left:
            stack.append(node.left)
        if node.right:
            stack.append(node.right)
    return root


# ---------- The bug people write (shown, not a solution) ----------

def invert_bug(root):
    if not root:
        return None
    root.left = invert_bug(root.right)
    root.right = invert_bug(root.left)
    return root


# ---------- Helpers: build and read trees (LeetCode level-order lists) ----------

def build(level):
    """[8, 12, 6, None, 5] -> the tree. None marks a missing child."""
    if not level or level[0] is None:
        return None
    nodes = [Node(v) if v is not None else None for v in level]
    kids = iter(nodes[1:])
    for node in nodes:
        if node is None:
            continue
        node.left = next(kids, None)
        node.right = next(kids, None)
    return nodes[0]


def to_list(root):
    """Level-order list, with None for a missing child and no trailing None, like LeetCode."""
    out, queue = [], [root]
    while queue:
        node = queue.pop(0)
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def paths(root):
    """{path: val}, where a path is the string of L and R steps from the root."""
    found = {}

    def go(node, path):
        if node:
            found[path] = node.val
            go(node.left, path + "L")
            go(node.right, path + "R")

    go(root, "")
    return found


def nodes_of(root):
    """Every node object in the tree."""
    out = []
    stack = [root] if root else []
    while stack:
        n = stack.pop()
        out.append(n)
        stack += [k for k in (n.left, n.right) if k]
    return out


def example():
    """The tree the walks use, as a level-order list: 8 over 12 and 6; 12 over 10 and 15; 6 over a lone 11."""
    return build([8, 12, 6, 10, 15, None, 11])


# ---------- Traces for the figures (same logic, recording what happens) ----------

def copy_trace(root):
    """invert_copy, recording each new node as (value, path in the NEW tree) in creation order."""
    events = []

    def go(node, path):
        if not node:
            return
        events.append((node.val, path))
        go(node.right, path + "L")   # the old right side becomes the new left
        go(node.left, path + "R")

    go(root, "")
    return events


def invert_trace(root):
    """invert_tree, recording ("push", v) when a call starts, ("swap", v) when the two sides swap, ("pop", v)
    when the call returns. Calls on an empty spot record nothing."""
    events = []

    def go(node):
        if not node:
            return None
        events.append(("push", node.val))
        left = go(node.left)
        right = go(node.right)
        node.left = right
        node.right = left
        events.append(("swap", node.val))
        events.append(("pop", node.val))
        return node

    go(root)
    return events


def stack_trace(root):
    """invert_stack, recording ("pop", v), ("swap", v) and ("push", v) in order."""
    events = []
    stack = [root] if root else []
    if root:
        events.append(("push", root.val))
    while stack:
        node = stack.pop()
        events.append(("pop", node.val))
        node.left, node.right = node.right, node.left
        events.append(("swap", node.val))
        if node.left:
            stack.append(node.left)
            events.append(("push", node.left.val))
        if node.right:
            stack.append(node.right)
            events.append(("push", node.right.val))
    return events

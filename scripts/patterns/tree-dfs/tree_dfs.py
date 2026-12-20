class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def has_path_sum(node, need):
    if not node:
        return False
    rest = need - node.val
    if not node.left and not node.right:
        return rest == 0
    return (has_path_sum(node.left, rest)
            or has_path_sum(node.right, rest))


def preorder(node, out):
    if not node:
        return
    out.append(node.val)
    preorder(node.left, out)
    preorder(node.right, out)


def inorder(node, out):
    if not node:
        return
    inorder(node.left, out)
    out.append(node.val)
    inorder(node.right, out)


def postorder(node, out):
    if not node:
        return
    postorder(node.left, out)
    postorder(node.right, out)
    out.append(node.val)


def preorder_stack(root):
    out = []
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        out.append(node.val)
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return out


def all_paths(node, need, path, found):
    if not node:
        return
    path.append(node.val)
    rest = need - node.val
    if not node.left and not node.right and rest == 0:
        found.append(list(path))
    all_paths(node.left, rest, path, found)
    all_paths(node.right, rest, path, found)
    path.pop()


# ---------- Traces for the figures (same logic, recording what happens) ----------

def path_sum_trace(node, need):
    """Events of has_path_sum, in order: ("push", val, need), ("leaf", val, need, ok),
    ("pop", val, result). Calls on an empty child are recorded as ("none",) and push nothing."""
    events = []

    def go(node, need):
        if not node:
            events.append(("none",))
            return False
        events.append(("push", node.val, need))
        rest = need - node.val
        if not node.left and not node.right:
            ok = rest == 0
            events.append(("leaf", node.val, need, ok))
            events.append(("pop", node.val, ok))
            return ok
        ok = go(node.left, rest) or go(node.right, rest)
        events.append(("pop", node.val, ok))
        return ok

    return go(node, need), events


def greedy_bigger_child(node):
    """The wrong shortcut: always step to the bigger child. Returns the path it takes."""
    path = []
    while node:
        path.append(node.val)
        kids = [k for k in (node.left, node.right) if k]
        node = max(kids, key=lambda k: k.val) if kids else None
    return path


def tour(node):
    """The three passes of a depth-first walk: ("pre", v), ("in", v), ("post", v) in time order."""
    ev = []

    def go(n):
        if not n:
            return
        ev.append(("pre", n.val))
        go(n.left)
        ev.append(("in", n.val))
        go(n.right)
        ev.append(("post", n.val))

    go(node)
    return ev


def stack_trace(root):
    """preorder_stack, recording the stack after each pop and after each round of pushes."""
    states = []
    stack = [root] if root else []
    states.append(("start", None, [n.val for n in stack]))
    while stack:
        node = stack.pop()
        states.append(("pop", node.val, [n.val for n in stack]))
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
        states.append(("push", node.val, [n.val for n in stack]))
    return states


def example():
    return Node(4, Node(2, Node(1), Node(3)), Node(7, Node(5), Node(9)))

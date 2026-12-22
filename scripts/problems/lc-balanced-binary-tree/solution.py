"""LeetCode 110, Balanced Binary Tree: every rung as its own function.

A tree is balanced when, at every node, the heights of the two sides differ by
at most one. Height counts nodes: an empty spot is 0 and a lone node is 1.

    balanced_top_down   rung 1: at every node, measure both sides from scratch
    is_balanced         rung 2: one pass, each call hands back a height or -1
    balanced_bug        the Watch out slip: compare before checking for -1
"""


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def height(node):
    if not node:
        return 0
    return 1 + max(height(node.left), height(node.right))


def balanced_top_down(node):
    if not node:
        return True
    gap = height(node.left) - height(node.right)
    if abs(gap) > 1:
        return False
    return (balanced_top_down(node.left)
            and balanced_top_down(node.right))


def check(node):
    if not node:
        return 0
    left = check(node.left)
    if left == -1:
        return -1
    right = check(node.right)
    if right == -1:
        return -1
    if abs(left - right) > 1:
        return -1
    return 1 + max(left, right)


def is_balanced(root):
    return check(root) != -1


def check_bug(node):
    if not node:
        return 0
    left = check_bug(node.left)
    right = check_bug(node.right)
    if abs(left - right) > 1:
        return -1
    return 1 + max(left, right)


def balanced_bug(root):
    """The slip from the Watch out card: a -1 from below is treated as a height."""
    return check_bug(root) != -1


# ---------- helpers: building trees ----------

def build(level):
    """A tree from LeetCode's level-order list, where None marks a missing child."""
    if not level or level[0] is None:
        return None
    root = Node(level[0])
    queue = [root]
    i = 1
    for node in queue:
        if i < len(level):
            if level[i] is not None:
                node.left = Node(level[i])
                queue.append(node.left)
            i += 1
        if i < len(level):
            if level[i] is not None:
                node.right = Node(level[i])
                queue.append(node.right)
            i += 1
    return root


def chain(n):
    """One long line of n nodes."""
    root = None
    for v in range(n, 0, -1):
        root = Node(v, root, None)
    return root


def full(n):
    """A balanced tree of n nodes, filled row by row."""
    return build(list(range(1, n + 1)))


# ---------- the examples the short uses (our own numbers) ----------
# BEFORE is balanced. EXAMPLE adds 3 and 11 under 8, which unbalances node 17.
BEFORE = [30, 17, 42, 8, None, 36, 50]
EXAMPLE = [30, 17, 42, 8, None, 36, 50, 3, 11]


def example():
    return build(EXAMPLE)


def watch_out_tree():
    """25 has the broken 17 on its left and nothing on its right."""
    return Node(25, example().left)


# ---------- traces and counters for the figures ----------

def top_down_visits(root):
    """Real nodes that height() visits while balanced_top_down runs, as written."""
    global height
    real, count = height, 0

    def counting(node):
        nonlocal count
        count += node is not None
        return real(node)

    height = counting
    try:
        balanced_top_down(root)
    finally:
        height = real
    return count


def one_pass_visits(root):
    """Real nodes that check() visits, as written."""
    global check
    real, count = check, 0

    def counting(node):
        nonlocal count
        count += node is not None
        return real(node)

    check = counting
    try:
        is_balanced(root)
    finally:
        check = real
    return count


def check_trace(root):
    """Events of check, in order: ("call", val), ("empty", parent_val, side),
    ("return", val, left, right, result). right is None when it was never asked."""
    events = []

    def go(node, parent=None, side=None):
        if not node:
            events.append(("empty", parent.val, side))
            return 0
        events.append(("call", node.val))
        left = go(node.left, node, "left")
        if left == -1:
            events.append(("return", node.val, left, None, -1))
            return -1
        right = go(node.right, node, "right")
        if right == -1 or abs(left - right) > 1:
            events.append(("return", node.val, left, right, -1))
            return -1
        res = 1 + max(left, right)
        events.append(("return", node.val, left, right, res))
        return res

    if root:
        go(root)
    return events


def top_down_trace(root):
    """The nodes balanced_top_down checks, in order: (val, left_height, right_height, ok)."""
    steps = []

    def go(node):
        if not node:
            return True
        a, b = height(node.left), height(node.right)
        ok = abs(a - b) <= 1
        steps.append((node.val, a, b, ok))
        return ok and go(node.left) and go(node.right)

    go(root)
    return steps

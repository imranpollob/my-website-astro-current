"""LeetCode 235, Lowest Common Ancestor of a Binary Search Tree: every rung as its own function.

Like LeetCode, p and q are nodes of the tree. Values are unique, p is not q, and both are in the tree.
A node counts as its own ancestor, so the answer can be p or q itself.

    lca_search_all   rung 1: ignore the order, search the whole tree for each node, compare the two paths
    lca_two_paths    rung 2: use the order to find each path directly, then compare the two paths
    lca_walk         rung 3: one walk down from the root, stop at the first node where they part
"""


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def find_path_anywhere(node, target, path):
    if not node:
        return False
    path.append(node)
    if (node.val == target
            or find_path_anywhere(node.left, target, path)
            or find_path_anywhere(node.right, target, path)):
        return True
    path.pop()
    return False


def last_shared(path_p, path_q):
    shared = None
    for a, b in zip(path_p, path_q):
        if a is not b:
            break
        shared = a
    return shared


def lca_search_all(root, p, q):
    path_p, path_q = [], []
    find_path_anywhere(root, p.val, path_p)
    find_path_anywhere(root, q.val, path_q)
    return last_shared(path_p, path_q)


def path_by_order(root, target):
    path, node = [], root
    while node:
        path.append(node)
        if target == node.val:
            break
        node = node.left if target < node.val else node.right
    return path


def lca_two_paths(root, p, q):
    return last_shared(path_by_order(root, p.val), path_by_order(root, q.val))


def lca_walk(root, p, q):
    lo, hi = sorted((p.val, q.val))
    node = root
    while node:
        if hi < node.val:
            node = node.left
        elif lo > node.val:
            node = node.right
        else:
            return node


def lca_bug_first_is_smaller(root, p, q):
    """The slip from the Watch out card: it treats the first node as the smaller one."""
    lo, hi = p.val, q.val
    node = root
    while node:
        if hi < node.val:
            node = node.left
        elif lo > node.val:
            node = node.right
        else:
            return node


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


def find(root, val):
    """The node holding val, by plain search of the whole tree (no use of the order)."""
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        if node.val == val:
            return node
        stack += [k for k in (node.left, node.right) if k]
    return None


def insert_all(values):
    """A binary search tree made by inserting the values one by one, in the given order."""
    root = None
    for v in values:
        if root is None:
            root = Node(v)
            continue
        node = root
        while True:
            if v < node.val:
                if node.left is None:
                    node.left = Node(v)
                    break
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(v)
                    break
                node = node.right
    return root


def balanced(lo, hi):
    """A balanced binary search tree holding every integer from lo to hi."""
    if lo > hi:
        return None
    mid = (lo + hi) // 2
    return Node(mid, balanced(lo, mid - 1), balanced(mid + 1, hi))


def line(n):
    """The tallest tree: values 1..n, each the right child of the one before."""
    root = None
    for v in range(n, 0, -1):
        root = Node(v, None, root)
    return root


def size(root):
    n, stack = 0, [root] if root else []
    while stack:
        node = stack.pop()
        n += 1
        stack += [k for k in (node.left, node.right) if k]
    return n


def height(root):
    """Levels in the tree (an empty tree has 0), counted without recursion."""
    best, stack = 0, [(root, 1)] if root else []
    while stack:
        node, d = stack.pop()
        best = max(best, d)
        stack += [(k, d + 1) for k in (node.left, node.right) if k]
    return best


# ---------- the example the short uses (our own numbers) ----------
# 20 has children 8 and 30; 8 has 4 and 12; 12 has 10 and 14; 30 has 24 and 36.
EXAMPLE = [20, 8, 30, 4, 12, 24, 36, None, None, 10, 14]


def example():
    return build(EXAMPLE)


# ---------- traces and counters for the figures (same logic, recording what happens) ----------

def search_trace(root, target):
    """Events of find_path_anywhere, in order: ("visit", val), ("found", val), ("back", val)."""
    events = []

    def go(node):
        if not node:
            return False
        events.append(("visit", node.val))
        if node.val == target:
            events.append(("found", node.val))
            return True
        if go(node.left) or go(node.right):
            return True
        events.append(("back", node.val))
        return False

    go(root)
    return events


def search_visits(root, target):
    """How many nodes find_path_anywhere looks at before it finds target (iterative, any tree height)."""
    n = 0
    stack = [root] if root else []
    while stack:
        node = stack.pop()
        n += 1
        if node.val == target:
            return n
        stack += [k for k in (node.right, node.left) if k]
    return n


def order_trace(root, target):
    """Steps of path_by_order: (val, "left" | "right" | "found")."""
    steps, node = [], root
    while node:
        if target == node.val:
            steps.append((node.val, "found"))
            break
        side = "left" if target < node.val else "right"
        steps.append((node.val, side))
        node = node.left if target < node.val else node.right
    return steps


def walk_trace(root, p, q):
    """Steps of lca_walk: (val, "left" | "right" | "stop")."""
    lo, hi = sorted((p.val, q.val))
    steps, node = [], root
    while node:
        if hi < node.val:
            steps.append((node.val, "left"))
            node = node.left
        elif lo > node.val:
            steps.append((node.val, "right"))
            node = node.right
        else:
            steps.append((node.val, "stop"))
            return steps
    return steps

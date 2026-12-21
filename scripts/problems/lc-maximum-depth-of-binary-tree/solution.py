"""LeetCode 104, Maximum Depth of Binary Tree: every rung as its own function.

Depth counts nodes: an empty tree is 0 and a lone node is 1.

    depth_all_paths   rung 1: write down every root to leaf path, keep the longest
    max_depth         rung 2: each node asks its children, returns 1 + the larger answer
    depth_levels      rung 3: count the levels one row at a time (no recursion)
    depth_stack       rung 4: depth-first with your own stack of (node, depth) (no recursion)
"""


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def all_paths(node, path, found):
    if not node:
        return
    path.append(node.val)
    if not node.left and not node.right:
        found.append(list(path))
    all_paths(node.left, path, found)
    all_paths(node.right, path, found)
    path.pop()


def depth_all_paths(root):
    found = []
    all_paths(root, [], found)
    return max((len(p) for p in found), default=0)


def max_depth(node):
    if not node:
        return 0
    left = max_depth(node.left)
    right = max_depth(node.right)
    return 1 + max(left, right)


def depth_levels(root):
    depth = 0
    level = [root] if root else []
    while level:
        depth += 1
        level = [kid for node in level for kid in (node.left, node.right) if kid]
    return depth


def depth_stack(root):
    best = 0
    stack = [(root, 1)] if root else []
    while stack:
        node, d = stack.pop()
        best = max(best, d)
        for kid in (node.right, node.left):
            if kid:
                stack.append((kid, d + 1))
    return best


def depth_bug_empty_is_one(node):
    """The slip from the Watch out card: an empty spot returns one instead of zero."""
    if not node:
        return 1
    left = depth_bug_empty_is_one(node.left)
    right = depth_bug_empty_is_one(node.right)
    return 1 + max(left, right)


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


def chain(n, side="right"):
    """One long line of n nodes."""
    root = None
    for v in range(n, 0, -1):
        root = Node(v, root, None) if side == "left" else Node(v, None, root)
    return root


def comb(spine):
    """A spine of `spine` nodes, each with a leaf hanging on its left; 2 * spine nodes in all."""
    root = None
    for v in range(spine, 0, -1):
        root = Node(v, Node(-v), root)
    return root


def size(root):
    n, stack = 0, [root] if root else []
    while stack:
        node = stack.pop()
        n += 1
        stack += [k for k in (node.left, node.right) if k]
    return n


def path_copies(root):
    """How many node values depth_all_paths writes into its paths: the sum of the path lengths.
    Iterative, so it also works for trees too deep for the recursive version."""
    total, stack = 0, [(root, 1)] if root else []
    while stack:
        node, d = stack.pop()
        if not node.left and not node.right:
            total += d
        stack += [(k, d + 1) for k in (node.left, node.right) if k]
    return total


# ---------- the example the short uses (our own numbers) ----------
# 8 has children 5 and 12; 5 has 2 and 6; 6 has a left child 4; 12 has a right child 9.
EXAMPLE = [8, 5, 12, 2, 6, None, 9, None, None, 4]


def example():
    return build(EXAMPLE)


# ---------- traces for the figures (same logic, recording what happens) ----------

def paths_in_order(root):
    found = []
    all_paths(root, [], found)
    return found


def depth_trace(root):
    """Events of max_depth, in order: ("call", val), ("empty", parent_val, "left" or "right"),
    ("return", val, left_answer, right_answer, result)."""
    events = []

    def go(node, parent=None, side=None):
        if not node:
            events.append(("empty", parent.val, side))
            return 0
        events.append(("call", node.val))
        left = go(node.left, node, "left")
        right = go(node.right, node, "right")
        res = 1 + max(left, right)
        events.append(("return", node.val, left, right, res))
        return res

    if root:
        go(root)
    return events


def levels_trace(root):
    """The levels depth_levels walks through, as lists of values."""
    out, level = [], [root] if root else []
    while level:
        out.append([n.val for n in level])
        level = [kid for node in level for kid in (node.left, node.right) if kid]
    return out

"""LeetCode 230, Kth Smallest Element in a BST: every rung as its own function.

The tree is a binary search tree: for every node, everything in its left subtree is smaller
and everything in its right subtree is bigger. k counts from one and never exceeds the node count.

    kth_sort        rung 1 (obvious): visit every node, sort all the numbers, take the kth
    kth_in_order    rung 2: read the tree in order (left, node, right); it comes out sorted, take the kth
    kth_stop        rung 3: read in order with your own stack and stop at the kth number
    kth_by_size     rung 4 (the follow up): each node keeps the size of its subtree, so one walk down finds the kth
    kth_bug         NOT a rung: the Watch out bug, counting from zero
"""


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
        self.size = 1 + size_of(left) + size_of(right)     # numbers in this subtree, kept for rung 4


def size_of(node):
    return 0 if node is None else node.size


# ---------- Rung 1: the obvious way. Ignore the order, collect every number, sort ----------

def kth_sort(root, k):
    nums = []

    def visit(node):
        if node is None:
            return
        nums.append(node.val)          # parent first, then the left side, then the right side
        visit(node.left)
        visit(node.right)

    visit(root)
    nums.sort()
    return nums[k - 1]


# ---------- Rung 2: read in order. A search tree comes out sorted, so no sort ----------

def kth_in_order(root, k):
    nums = []

    def visit(node):
        if node is None:
            return
        visit(node.left)
        nums.append(node.val)
        visit(node.right)

    visit(root)
    return nums[k - 1]


# ---------- Rung 3: read in order with your own stack, and stop at the kth ----------

def kth_stop(root, k):
    stack, node = [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right


# ---------- Rung 4 (the follow up): every node knows its subtree size ----------

def kth_by_size(node, k):
    while node:
        left = size_of(node.left)
        if k <= left:
            node = node.left
        elif k == left + 1:
            return node.val
        else:
            k -= left + 1
            node = node.right


# ---------- Not a rung: the Watch out bug, k counted from zero ----------

def kth_bug(root, k):
    nums = []

    def visit(node):
        if node is None:
            return
        visit(node.left)
        nums.append(node.val)
        visit(node.right)

    visit(root)
    return nums[k]


# ---------- Keeping the sizes right while the tree changes (for the follow up) ----------

def insert(node, val):
    """Put val in (equal goes right) and fix the sizes on the way back up. Returns the new subtree root."""
    if node is None:
        return Node(val)
    if val < node.val:
        node.left = insert(node.left, val)
    else:
        node.right = insert(node.right, val)
    node.size += 1
    return node


def delete(node, val):
    """Remove one node holding val (if there is one) and fix the sizes on the way back up."""
    if node is None:
        return None
    if val < node.val:
        node.left = delete(node.left, val)
    elif val > node.val:
        node.right = delete(node.right, val)
    else:
        if node.left is None:
            return node.right
        if node.right is None:
            return node.left
        nxt = node.right                       # the next number up: leftmost node of the right side
        while nxt.left:
            nxt = nxt.left
        node.val = nxt.val
        node.right = delete(node.right, nxt.val)
    node.size = 1 + size_of(node.left) + size_of(node.right)
    return node


# ---------- Helpers for the tests and the figures ----------

def build(spec):
    """A tree from LeetCode's level order list, with None for an empty spot. [] gives None."""
    if not spec or spec[0] is None:
        return None
    nodes = [[spec[0], None, None]]
    queue = [nodes[0]]
    i = 1
    while queue and i < len(spec):
        n = queue.pop(0)
        for side in (1, 2):
            if i < len(spec) and spec[i] is not None:
                n[side] = [spec[i], None, None]
                queue.append(n[side])
            i += 1

    def make(n):
        if n is None:
            return None
        return Node(n[0], make(n[1]), make(n[2]))

    return make(nodes[0])


def build_bst(values):
    root = None
    for v in values:
        root = insert(root, v)
    return root


def in_order(root):
    """All numbers, left then node then right, iteratively so any depth works."""
    out, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        out.append(node.val)
        node = node.right
    return out


def height(root):
    best, stack = 0, [(root, 1)] if root else []
    while stack:
        n, d = stack.pop()
        best = max(best, d)
        for c in (n.left, n.right):
            if c:
                stack.append((c, d + 1))
    return best


def as_paths(node, path=""):
    """{path: val}, path "" for the root and then L or R per step down."""
    if node is None:
        return {}
    d = {path: node.val}
    d.update(as_paths(node.left, path + "L"))
    d.update(as_paths(node.right, path + "R"))
    return d


def sizes_by_path(node, path=""):
    if node is None:
        return {}
    d = {path: node.size}
    d.update(sizes_by_path(node.left, path + "L"))
    d.update(sizes_by_path(node.right, path + "R"))
    return d


def trace_sort(root, k):
    """Rung 1: (the numbers in visit order, the sorted numbers, the answer). Visit order is parent, left, right."""
    order = []

    def visit(node):
        if node is None:
            return
        order.append(node.val)
        visit(node.left)
        visit(node.right)

    visit(root)
    return order, sorted(order), sorted(order)[k - 1]


def trace_in_order(root):
    """Rung 2: the numbers in the order the recursive walk appends them."""
    out = []

    def visit(node):
        if node is None:
            return
        visit(node.left)
        out.append(node.val)
        visit(node.right)

    visit(root)
    return out


def trace_stop(root, k):
    """What kth_stop does, line for line: ("push", val) for each node put on the stack, ("pop", val, k_left)
    for each node taken off with the count already reduced. The last event is ("answer", val)."""
    events = []
    stack, node = [], root
    while stack or node:
        while node:
            stack.append(node)
            events.append(("push", node.val))
            node = node.left
        node = stack.pop()
        k -= 1
        events.append(("pop", node.val, k))
        if k == 0:
            events.append(("answer", node.val))
            return events
        node = node.right


def trace_by_size(root, k):
    """What kth_by_size does: ("at", val, left_size, k) at each node it stands on, then ("go", "L" or "R", new_k),
    and last ("answer", val)."""
    events, node = [], root
    while node:
        left = size_of(node.left)
        events.append(("at", node.val, left, k))
        if k <= left:
            events.append(("go", "L", k))
            node = node.left
        elif k == left + 1:
            events.append(("answer", node.val))
            return events
        else:
            k -= left + 1
            events.append(("go", "R", k))
            node = node.right

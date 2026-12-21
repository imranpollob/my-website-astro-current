"""LeetCode 102, Binary Tree Level Order Traversal: three rungs, plus the traces the figures use.

A tree is made of Node objects (val, left, right). The answer is a list of lists: one list
per level, top to bottom, and each list runs left to right. An empty tree gives [].
No rung changes the tree it is given.
"""
from collections import deque


class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


# ---------- Rung 1: the obvious way, walk from the top once for every level ----------
def nodes_at_depth(root, depth):
    found = []
    stack = [(root, 0)] if root else []
    while stack:
        node, d = stack.pop()
        if d == depth:
            found.append(node.val)
            continue
        for child in node.right, node.left:
            if child:
                stack.append((child, d + 1))
    return found


def level_order_rewalk(root):
    levels = []
    depth = 0
    while True:
        level = nodes_at_depth(root, depth)
        if not level:
            return levels
        levels.append(level)
        depth += 1


# ---------- Rung 2: the level loop with a queue (introduced by the Tree BFS pattern short) ----------
def level_order(root):
    levels = []
    queue = deque([root] if root else [])
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            for child in node.left, node.right:
                if child:
                    queue.append(child)
        levels.append(level)
    return levels


# ---------- Rung 3: a second way, one depth-first walk that carries the level number ----------
def level_order_depth_first(root):
    levels = []

    def visit(node, depth):
        if node is None:
            return
        if depth == len(levels):
            levels.append([])
        levels[depth].append(node.val)
        visit(node.left, depth + 1)
        visit(node.right, depth + 1)

    visit(root, 0)
    return levels


# ---------- The bug people write: loop on the queue itself, so no level ever ends ----------
def level_order_no_count_bug(root):
    levels = []
    queue = deque([root] if root else [])
    while queue:
        level = []
        while queue:
            node = queue.popleft()
            level.append(node.val)
            for child in node.left, node.right:
                if child:
                    queue.append(child)
        levels.append(level)
    return levels


# ---------- Helpers for the tests and the cards (not shown in figures) ----------
def from_list(values):
    """Build a tree from LeetCode's list form, with None for a missing child: [3, 9, 20, None, None, 15, 7]."""
    if not values:
        return None
    root = Node(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values) and values[i] is not None:
            node.left = Node(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = Node(values[i])
            queue.append(node.right)
        i += 1
    return root


def from_positions(vals):
    """vals maps a heap position (root 1, children 2p and 2p + 1) to a value. Every parent must be present."""
    nodes = {p: Node(v) for p, v in vals.items()}
    for p, n in nodes.items():
        if p > 1:
            parent = nodes[p // 2]
            if p % 2 == 0:
                parent.left = n
            else:
                parent.right = n
    return nodes.get(1)


def levels_by_position(vals):
    """An independent oracle: level = bit length of the position, order within a level = position order."""
    out = {}
    for p in sorted(vals):
        out.setdefault(p.bit_length() - 1, []).append(vals[p])
    return [out[k] for k in sorted(out)]


def example_tree():
    """The tree on the cards: levels [40], [25, 60], [35, 50, 75], [10, 80]. 25 has no left child."""
    return Node(40,
                Node(25, None, Node(35, Node(10))),
                Node(60, Node(50), Node(75, None, Node(80))))


def chain(n):
    """A tree of n nodes where every node has only a right child (values 1 to n)."""
    root = None
    for v in range(n, 0, -1):
        root = Node(v, None, root)
    return root


def complete_tree(n):
    """The complete tree with n nodes (values 1 to n, filled level by level)."""
    nodes = [Node(v) for v in range(1, n + 1)]
    for i, node in enumerate(nodes):
        if 2 * i + 1 < n:
            node.left = nodes[2 * i + 1]
        if 2 * i + 2 < n:
            node.right = nodes[2 * i + 2]
    return nodes[0] if nodes else None


def rewalk_trace(root):
    """For each pass of rung 1, in order: (depth asked for, values visited in order, values kept).
    The last pass keeps nothing, and that is what stops the loop."""
    passes = []
    depth = 0
    while True:
        visited, found = [], []
        stack = [(root, 0)] if root else []
        while stack:
            node, d = stack.pop()
            visited.append(node.val)
            if d == depth:
                found.append(node.val)
                continue
            for child in node.right, node.left:
                if child:
                    stack.append((child, d + 1))
        passes.append((depth, visited, found))
        if not found:
            return passes
        depth += 1


def rewalk_visits(root):
    """Total visits rung 1 makes."""
    return sum(len(v) for _, v, _ in rewalk_trace(root))


def bfs_trace(root):
    """Events of the level loop, in order: ("level", size, queue_vals), ("take", val), ("add", val)."""
    events = []
    queue = deque([root] if root else [])
    while queue:
        events.append(("level", len(queue), [n.val for n in queue]))
        for _ in range(len(queue)):
            node = queue.popleft()
            events.append(("take", node.val))
            for child in node.left, node.right:
                if child:
                    queue.append(child)
                    events.append(("add", child.val))
    return events


def depth_first_trace(root):
    """Rung 3 as events, in order: (value, depth, how many lists exist after this node is placed)."""
    events = []
    count = [0]

    def visit(node, depth):
        if node is None:
            return
        if depth == count[0]:
            count[0] += 1
        events.append((node.val, depth, count[0]))
        visit(node.left, depth + 1)
        visit(node.right, depth + 1)

    visit(root, 0)
    return events


def height(root):
    return len(level_order(root))

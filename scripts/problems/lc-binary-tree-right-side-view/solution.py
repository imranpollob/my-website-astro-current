"""LeetCode 199, Binary Tree Right Side View: three rungs, plus the traces the figures use.

A tree is made of Node objects (val, left, right). The answer is the list of values you can see
from the right: the rightmost node of every level, top to bottom. An empty tree gives [].
No rung changes the tree it is given.
"""
from collections import deque


class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


# ---------- Rung 1: the obvious way, walk from the top once for every level ----------
def last_at_depth(root, depth):
    last = None
    stack = [(root, 0)] if root else []
    while stack:
        node, d = stack.pop()
        if d == depth:
            last = node
            continue
        for child in node.right, node.left:
            if child:
                stack.append((child, d + 1))
    return last


def right_view_rewalk(root):
    view = []
    while True:
        node = last_at_depth(root, len(view))
        if node is None:
            return view
        view.append(node.val)


# ---------- Rung 2: the level loop with a queue (introduced by the Tree BFS pattern short) ----------
def right_view(root):
    view = []
    queue = deque([root] if root else [])
    while queue:
        size = len(queue)
        for i in range(size):
            node = queue.popleft()
            if i == size - 1:
                view.append(node.val)
            for child in node.left, node.right:
                if child:
                    queue.append(child)
    return view


# ---------- Rung 3: a second way, depth first with the right child first ----------
def right_view_depth_first(root):
    view = []

    def visit(node, depth):
        if node is None:
            return
        if depth == len(view):
            view.append(node.val)
        visit(node.right, depth + 1)
        visit(node.left, depth + 1)

    visit(root, 0)
    return view


# ---------- The tempting shortcut, wrong on purpose (the "Think first" card) ----------
def right_children_only_bug(root):
    view = []
    while root:
        view.append(root.val)
        root = root.right
    return view


# ---------- The "Watch out" bug, wrong on purpose: it asks the live queue, not the saved size ----------
def right_view_live_size_bug(root):
    view = []
    queue = deque([root] if root else [])
    while queue:
        for i in range(len(queue)):
            node = queue.popleft()
            if i == len(queue) - 1:
                view.append(node.val)
            for child in node.left, node.right:
                if child:
                    queue.append(child)
    return view


# ---------- traces for the figures ----------
def rewalk_trace(root):
    """One entry per walk: (depth, values visited in order, value kept or None).
    The last walk finds nothing."""
    walks = []
    depth = 0
    while True:
        visited, last = [], None
        stack = [(root, 0)] if root else []
        while stack:
            node, d = stack.pop()
            visited.append(node.val)
            if d == depth:
                last = node.val
                continue
            for child in node.right, node.left:
                if child:
                    stack.append((child, d + 1))
        walks.append((depth, visited, last))
        if last is None:
            return walks
        depth += 1


def rewalk_visits(root):
    return sum(len(visited) for _, visited, _ in rewalk_trace(root))


def bfs_trace(root):
    """Events of the level loop, in order:
    ("level", size, queue_vals), ("take", val), ("add", val), ("see", val)."""
    events = []
    queue = deque([root] if root else [])
    while queue:
        size = len(queue)
        events.append(("level", size, [n.val for n in queue]))
        for i in range(size):
            node = queue.popleft()
            events.append(("take", node.val))
            if i == size - 1:
                events.append(("see", node.val))
            for child in node.left, node.right:
                if child:
                    queue.append(child)
                    events.append(("add", child.val))
    return events


def depth_first_trace(root):
    """(value, depth, kept) for every node in the order rung 3 visits it."""
    out = []
    seen = []

    def visit(node, depth):
        if node is None:
            return
        kept = depth == len(seen)
        if kept:
            seen.append(node.val)
        out.append((node.val, depth, kept))
        visit(node.right, depth + 1)
        visit(node.left, depth + 1)

    visit(root, 0)
    return out


def live_size_trace(root):
    """For the buggy loop: one (i, nodes left in the queue at the check, value, picked) per taken node."""
    out = []
    queue = deque([root] if root else [])
    while queue:
        for i in range(len(queue)):
            node = queue.popleft()
            out.append((i, len(queue), node.val, i == len(queue) - 1))
            for child in node.left, node.right:
                if child:
                    queue.append(child)
    return out


# ---------- builders ----------
def from_list(values):
    """LeetCode's level-order list, with None for a missing child."""
    if not values or values[0] is None:
        return None
    root = Node(values[0])
    queue = deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        for side in "left", "right":
            if i < len(values) and values[i] is not None:
                child = Node(values[i])
                setattr(node, side, child)
                queue.append(child)
            i += 1
    return root


def example_tree():
    """The tree on the cards: levels [12], [17, 15], [11, 19, 20], [14, 18]. The view is 12, 15, 20, 18."""
    return Node(12,
                Node(17, Node(11), Node(19, Node(14), Node(18))),
                Node(15, None, Node(20)))


def chain(n):
    """n nodes, one under another, all to the left."""
    root = None
    for v in range(n, 0, -1):
        root = Node(v, root, None)
    return root


def complete_tree(n):
    """n nodes filling the levels from the top, left to right."""
    return from_list(list(range(1, n + 1)))


# ---------- memory use, for the cost card ----------
def most_waiting(root):
    """The most nodes in the queue at once during rung 2."""
    best, queue = 0, deque([root] if root else [])
    while queue:
        best = max(best, len(queue))
        node = queue.popleft()
        for child in node.left, node.right:
            if child:
                queue.append(child)
                best = max(best, len(queue))
    return best


def deepest_calls(root):
    """The most calls on rung 3's stack that hold a node."""
    return 0 if root is None else 1 + max(deepest_calls(root.left), deepest_calls(root.right))

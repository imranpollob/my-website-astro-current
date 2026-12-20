from collections import deque


class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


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


# ---------- helpers for the cards (not shown in figures) ----------

def example_tree():
    """The tree on the cards: levels [5], [2, 9], [7, 4, 6, 1], [3, 8]."""
    return Node(5,
                Node(2, Node(7), Node(4)),
                Node(9, Node(6, None, Node(3)), Node(1, Node(8))))


def bfs_trace(root):
    """Events of the level loop, in order:
    ("level", size, queue_vals), ("take", val), ("add", val)."""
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


def preorder(root):
    return [] if root is None else [root.val] + preorder(root.left) + preorder(root.right)


def right_chain(root):
    out = []
    while root:
        out.append(root.val)
        root = root.right
    return out


def level_averages(root):
    return [sum(lv) / len(lv) for lv in level_order(root)]


def min_depth(root):
    """Depth of the first leaf the level loop meets (root is depth 1)."""
    depth = 0
    queue = deque([root] if root else [])
    while queue:
        depth += 1
        for _ in range(len(queue)):
            node = queue.popleft()
            if not node.left and not node.right:
                return depth
            for child in node.left, node.right:
                if child:
                    queue.append(child)
    return 0


def zigzag(root):
    return [lv if k % 2 == 0 else lv[::-1] for k, lv in enumerate(level_order(root))]


def full_tree(depth, start=1):
    """A full tree with the given number of levels (values in level order)."""
    vals = iter(range(start, start + 2 ** depth))
    def build(d):
        if d == depth:
            return None
        n = Node(next(vals))
        return n
    root = build(0)
    level = [root]
    for d in range(1, depth):
        nxt = []
        for n in level:
            n.left, n.right = build(d), build(d)
            nxt += [n.left, n.right]
        level = nxt
    return root


def max_queue(root):
    """The most nodes waiting in the queue at once during the level loop."""
    best, queue = 0, deque([root] if root else [])
    while queue:
        best = max(best, len(queue))
        node = queue.popleft()
        for child in node.left, node.right:
            if child:
                queue.append(child)
                best = max(best, len(queue))
    return best


def first_leaf_taken(root):
    queue = deque([root] if root else [])
    while queue:
        node = queue.popleft()
        if not node.left and not node.right:
            return node.val
        for child in node.left, node.right:
            if child:
                queue.append(child)
    return None

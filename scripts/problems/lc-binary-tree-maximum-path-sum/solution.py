class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 1: the obvious way. Try every node as the top, and walk down each side afresh ----------

def best_chain(n):
    """The biggest sum of a straight chain that starts at n and goes down. Zero for an empty spot."""
    if n is None:
        return 0
    return n.val + max(0, best_chain(n.left), best_chain(n.right))


def max_path_every_top(root):
    best = root.val
    for n in all_nodes(root):
        left = max(best_chain(n.left), 0)
        right = max(best_chain(n.right), 0)
        best = max(best, left + n.val + right)
    return best


# ---------- Rung 2: one walk. Each node hands up its best chain and records its own bend ----------

def max_path_sum(root):
    best = root.val

    def gain(n):
        nonlocal best
        if n is None:
            return 0
        left = max(gain(n.left), 0)
        right = max(gain(n.right), 0)
        best = max(best, left + n.val + right)
        return n.val + max(left, right)

    gain(root)
    return best


# ---------- Not rungs: the usual bugs, kept to show they fail ----------

def max_path_best_from_zero(root):
    """Starts the best at zero. Wrong when every number is negative: it returns 0, a path with no nodes."""
    best = 0

    def gain(n):
        nonlocal best
        if n is None:
            return 0
        left = max(gain(n.left), 0)
        right = max(gain(n.right), 0)
        best = max(best, left + n.val + right)
        return n.val + max(left, right)

    gain(root)
    return best


def max_path_hand_up_both(root):
    """Hands up both sides. Wrong: the parent then adds a fork, which is not a path."""
    best = root.val

    def gain(n):
        nonlocal best
        if n is None:
            return 0
        left = max(gain(n.left), 0)
        right = max(gain(n.right), 0)
        best = max(best, left + n.val + right)
        return n.val + left + right

    gain(root)
    return best


def max_path_no_clamp(root):
    """Never drops a negative chain. Wrong when a side would only lower the sum."""
    best = root.val

    def gain(n):
        nonlocal best
        if n is None:
            return 0
        left = gain(n.left) if n.left else 0
        right = gain(n.right) if n.right else 0
        best = max(best, left + n.val + right)
        return n.val + max(left, right)

    gain(root)
    return best


# ---------- Helpers for the tests and the figures ----------

def all_nodes(root):
    """Every node, parents before children, without recursion."""
    out, stack = [], [root]
    while stack:
        n = stack.pop()
        if n is None:
            continue
        out.append(n)
        stack.append(n.right)
        stack.append(n.left)
    return out


def build(spec):
    """A tree from LeetCode's level order list, with None for an empty spot. [] gives None."""
    if not spec or spec[0] is None:
        return None
    root = Node(spec[0])
    queue = [root]
    i = 1
    while queue and i < len(spec):
        node = queue.pop(0)
        if i < len(spec) and spec[i] is not None:
            node.left = Node(spec[i])
            queue.append(node.left)
        i += 1
        if i < len(spec) and spec[i] is not None:
            node.right = Node(spec[i])
            queue.append(node.right)
        i += 1
    return root


def line(n, val=1):
    """A tree shaped like one long line of n nodes, each a left child."""
    root = None
    for _ in range(n):
        root = Node(val, root)
    return root


def size(n):
    return 0 if n is None else 1 + size(n.left) + size(n.right)


def by_path(root):
    """{path: value}, the path "" for the root, then L or R per step down."""
    out, stack = {}, [(root, "")]
    while stack:
        n, p = stack.pop()
        if n is None:
            continue
        out[p] = n.val
        stack.append((n.right, p + "R"))
        stack.append((n.left, p + "L"))
    return out


def every_top_table(root):
    """Rung 1 on the example, in its visiting order: (path, left chain, right chain, bend), chains already floored at 0."""
    rows, stack = [], [(root, "")]
    while stack:
        n, p = stack.pop()
        if n is None:
            continue
        left = max(best_chain(n.left), 0)
        right = max(best_chain(n.right), 0)
        rows.append((p, left, right, left + n.val + right))
        stack.append((n.right, p + "R"))
        stack.append((n.left, p + "L"))
    return rows


def every_top_steps(root):
    """How many nodes rung 1 visits inside best_chain, over all tops."""
    count = 0

    def chain(n):
        nonlocal count
        if n is None:
            return 0
        count += 1
        return n.val + max(0, chain(n.left), chain(n.right))

    for n in all_nodes(root):
        chain(n.left)
        chain(n.right)
    return count


def every_top_steps_line(n):
    """every_top_steps on a line of n nodes, in closed form: the top at depth d walks the n - d - 1 nodes below it."""
    return n * (n - 1) // 2


def trace_gain(root):
    """What max_path_sum does, in order. ("call", path) when gain starts on a node, and
    ("return", path, left, right, bend, hand_up, best) when it ends. Empty spots are not listed."""
    events = []
    best = root.val

    def gain(n, p):
        nonlocal best
        if n is None:
            return 0
        events.append(("call", p))
        left = max(gain(n.left, p + "L"), 0)
        right = max(gain(n.right, p + "R"), 0)
        best = max(best, left + n.val + right)
        up = n.val + max(left, right)
        events.append(("return", p, left, right, left + n.val + right, up, best))
        return up

    gain(root, "")
    return best, events


def raw_gain(root):
    """{path: value gain hands up}, before the parent floors it at zero."""
    out = {}

    def gain(n, p):
        if n is None:
            return 0
        left = max(gain(n.left, p + "L"), 0)
        right = max(gain(n.right, p + "R"), 0)
        out[p] = n.val + max(left, right)
        return out[p]

    gain(root, "")
    return out


def path_sum(tree, paths):
    return sum(tree[p] for p in paths)

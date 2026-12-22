"""LeetCode 543, Diameter of Binary Tree: every rung as its own function.

The diameter is the number of LINKS on the longest path between any two nodes. A "depth" here
counts NODES: an empty spot is 0 and a lone node is 1. So the longest path that turns at a node
has depth(left) + depth(right) links, with no extra one.

    diameter_every_top  rung 1: at every node, measure both sides afresh
    diameter            rung 2: one walk; each node records left + right and returns its depth
    diameter_stack      rung 2 again with your own stack, for trees too deep for recursion
"""


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Rung 1: the obvious way ----------

def depth(node):
    if not node:
        return 0
    return 1 + max(depth(node.left), depth(node.right))


def diameter_every_top(node):
    if not node:
        return 0
    through = depth(node.left) + depth(node.right)
    return max(through,
               diameter_every_top(node.left),
               diameter_every_top(node.right))


# ---------- Rung 2: one walk ----------

def diameter(root):
    best = 0

    def depth(node):
        nonlocal best
        if not node:
            return 0
        left = depth(node.left)
        right = depth(node.right)
        best = max(best, left + right)
        return 1 + max(left, right)

    depth(root)
    return best


def diameter_stack(root):
    """The same post-order walk with a list as the stack, so a long line cannot overflow."""
    best = 0
    depths = {None: 0}
    stack = [(root, False)] if root else []
    while stack:
        node, ready = stack.pop()
        if ready:
            left, right = depths[node.left], depths[node.right]
            best = max(best, left + right)
            depths[node] = 1 + max(left, right)
            continue
        stack.append((node, True))
        stack += [(kid, False) for kid in (node.right, node.left) if kid]
    return best


# ---------- Not rungs: the usual bugs, kept to show they fail ----------

def diameter_root_only(root):
    """Only looks at paths that turn at the root."""
    return depth(root.left) + depth(root.right) if root else 0


def diameter_counts_nodes(root):
    """Adds one for the top, so it counts the nodes on the path instead of the links."""
    best = 0

    def go(node):
        nonlocal best
        if not node:
            return 0
        left, right = go(node.left), go(node.right)
        best = max(best, left + right + 1)
        return 1 + max(left, right)

    go(root)
    return best


def diameter_pass_both(root):
    """Passes both sides up, so the parent measures a fork, which is not a path."""
    best = 0

    def go(node):
        nonlocal best
        if not node:
            return 0
        left, right = go(node.left), go(node.right)
        best = max(best, left + right)
        return 1 + left + right

    go(root)
    return best


# ---------- Helpers: building trees ----------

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
        root = Node(v, root)
    return root


def all_nodes(root):
    """Every node, parents before children, left before right, without recursion."""
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        if node:
            out.append(node)
            stack += [node.right, node.left]
    return out


# ---------- The example the short uses (our own numbers) ----------
#                      50
#                   /      \
#                30          80
#              /    \
#            20      40
#           /          \
#         10            60
#        /                \
#      90                  70
EXAMPLE = [50, 30, 80, 20, 40, None, None, 10, None, None, 60, 90, None, None, 70]


def example():
    return build(EXAMPLE)


# ---------- Traces and counts for the figures and the cost card ----------

def every_top_table(root):
    """Rung 1 in its visiting order: (value, left depth, right depth, links through it)."""
    return [(n.val, depth(n.left), depth(n.right), depth(n.left) + depth(n.right)) for n in all_nodes(root)]


def measure_visits(root):
    """{value: how many times rung 1's depth() steps onto that node}."""
    seen = {n.val: 0 for n in all_nodes(root)}
    for top in all_nodes(root):
        for side in (top.left, top.right):
            for n in all_nodes(side):
                seen[n.val] += 1
    return seen


def measure_steps_line(n):
    """sum(measure_visits(chain(n)).values()) in closed form: the top at depth d walks the nodes below it."""
    return n * (n - 1) // 2


def trace(root):
    """What diameter() does, in order: ("call", value) and
    ("return", value, left, right, through, passed_up, best)."""
    events = []
    best = 0

    def go(node):
        nonlocal best
        if not node:
            return 0
        events.append(("call", node.val))
        left = go(node.left)
        right = go(node.right)
        best = max(best, left + right)
        events.append(("return", node.val, left, right, left + right, 1 + max(left, right), best))
        return 1 + max(left, right)

    go(root)
    return events

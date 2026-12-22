"""LeetCode 1448, Count Good Nodes in Binary Tree: every rung as its own function.

A node is good when no node above it, on the way down from the root, holds a bigger number.
An equal number above does not spoil it. The root is always good.

    good_parent_only   NOT a rung: compare each node with its parent only. Wrong.
    good_paths         rung 1: keep every number above, and find their biggest again at every node
    good_nodes         rung 2: pass down one number, the biggest above; hand back a count
    good_stack         rung 3: the same idea with your own stack, for very deep trees
    good_zero_start    NOT a rung: rung 2 with the biggest started at 0, wrong for negative numbers
"""
from math import inf


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Not a rung: look only at the parent. Counts nodes it should not ----------

def good_parent_only(node, parent=-inf):
    if node is None:
        return 0
    good = 1 if node.val >= parent else 0
    return (good + good_parent_only(node.left, node.val)
            + good_parent_only(node.right, node.val))


# ---------- Rung 1: keep all the numbers above, and look through them at every node ----------

def good_paths(node, above=()):
    if node is None:
        return 0
    good = 1 if node.val >= max(above, default=node.val) else 0
    path = above + (node.val,)
    return (good + good_paths(node.left, path)
            + good_paths(node.right, path))


# ---------- Rung 2: pass down only the biggest number so far ----------

def good_nodes(node, best=-inf):
    if node is None:
        return 0
    good = 1 if node.val >= best else 0
    best = max(best, node.val)
    left = good_nodes(node.left, best)
    right = good_nodes(node.right, best)
    return good + left + right


# ---------- Rung 3: the same idea, with your own stack instead of nested calls ----------

def good_stack(root):
    count, stack = 0, [(root, -inf)]
    while stack:
        node, best = stack.pop()
        if node is None:
            continue
        if node.val >= best:
            count += 1
        best = max(best, node.val)
        stack.append((node.right, best))
        stack.append((node.left, best))
    return count


# ---------- Not a rung: the Watch out bug. Start the biggest number at zero ----------

def good_zero_start(node, best=0):
    if node is None:
        return 0
    good = 1 if node.val >= best else 0
    best = max(best, node.val)
    left = good_zero_start(node.left, best)
    right = good_zero_start(node.right, best)
    return good + left + right


# ---------- Helpers for the tests and the figures ----------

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


def trace_paths(root):
    """What good_paths does at every node, in call order: (path, val, numbers above, good).
    The path is "" for the root, then L or R per step down."""
    events = []

    def go(node, above, path):
        if node is None:
            return
        good = node.val >= max(above, default=node.val)
        events.append((path, node.val, above, good))
        go(node.left, above + (node.val,), path + "L")
        go(node.right, above + (node.val,), path + "R")

    go(root, (), "")
    return events


def lookups(root):
    """How many numbers above good_paths looks at in all: max() reads every one of them."""
    total, stack = 0, [(root, 0)]
    while stack:
        node, depth = stack.pop()
        if node is None:
            continue
        total += depth
        stack += [(node.left, depth + 1), (node.right, depth + 1)]
    return total


def trace_nodes(root):
    """What good_nodes does, in order, for real nodes only.
    ("call", path, val, best, good) when a call starts, with the biggest number above it,
    ("return", path, val, count) when it hands its count back up."""
    events = []

    def go(node, best, path):
        if node is None:
            return 0
        good = 1 if node.val >= best else 0
        events.append(("call", path, node.val, best, bool(good)))
        best = max(best, node.val)
        left = go(node.left, best, path + "L")
        right = go(node.right, best, path + "R")
        events.append(("return", path, node.val, good + left + right))
        return good + left + right

    return go(root, -inf, ""), events


def trace_stack(root):
    """What good_stack does: the stack of (path, val, best) at the start, then one
    ("pop", path, val, best, good, stack after the pushes) for each real node taken off."""
    count = 0
    stack = [(root, -inf, "")]
    events = []
    while stack:
        node, best, path = stack.pop()
        if node is None:
            continue
        good = node.val >= best
        count += good
        top = max(best, node.val)
        stack.append((node.right, top, path + "R"))
        stack.append((node.left, top, path + "L"))
        left = [(p, n.val, b) for n, b, p in stack if n is not None]
        events.append(("pop", path, node.val, best, good, left))
    return count, events

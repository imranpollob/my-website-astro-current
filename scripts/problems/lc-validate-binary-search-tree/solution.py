"""LeetCode 98, Validate Binary Search Tree: every rung as its own function.

A tree is a valid binary search tree when, for every node, every number in its left subtree is
strictly smaller and every number in its right subtree is strictly bigger.

    valid_children_only   NOT a rung: compare each node with its two children. Wrong.
    valid_scan            rung 1: for every node, scan everything below it, left and right
    valid                 rung 2: pass the allowed range (lo, hi) down; each node is checked once
    valid_inorder         rung 3: read the numbers in order with your own stack; each must beat the last
    valid_bug             NOT a rung: rung 2 started with the 32-bit limits, which rejects the limits themselves
"""
from math import inf


class Node:
    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# ---------- Not a rung: look only at the two children. Passes trees it should fail ----------

def valid_children_only(node):
    if node is None:
        return True
    if node.left and node.left.val >= node.val:
        return False
    if node.right and node.right.val <= node.val:
        return False
    return valid_children_only(node.left) and valid_children_only(node.right)


# ---------- Rung 1: for every node, scan every number below it ----------

def values(node):
    if node is None:
        return []
    return values(node.left) + [node.val] + values(node.right)


def valid_scan(node):
    if node is None:
        return True
    if any(v >= node.val for v in values(node.left)):
        return False
    if any(v <= node.val for v in values(node.right)):
        return False
    return valid_scan(node.left) and valid_scan(node.right)


# ---------- Rung 2: pass the allowed range down ----------

def valid(node, lo=-inf, hi=inf):
    if node is None:
        return True
    if not lo < node.val < hi:
        return False
    if not valid(node.left, lo, node.val):
        return False
    return valid(node.right, node.val, hi)


# ---------- Rung 3: read the numbers in order, each must be bigger than the last ----------

def valid_inorder(root):
    stack, prev, node = [], -inf, root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        if node.val <= prev:
            return False
        prev = node.val
        node = node.right
    return True


# ---------- Not a rung: the Watch out bug. Start from the 32-bit limits instead of infinity ----------

def valid_bug(node, lo=-2**31, hi=2**31 - 1):
    if node is None:
        return True
    if not lo < node.val < hi:
        return False
    if not valid_bug(node.left, lo, node.val):
        return False
    return valid_bug(node.right, node.val, hi)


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


def to_tuple(node):
    """A nested tuple (val, left, right), None for an empty spot."""
    if node is None:
        return None
    return (node.val, to_tuple(node.left), to_tuple(node.right))


def size(node):
    return 0 if node is None else 1 + size(node.left) + size(node.right)


def scan_count(node):
    """How many numbers valid_scan looks at in all, on a valid tree (no early exit):
    for every node, every number below it. A node is looked at once per ancestor."""
    if node is None:
        return 0
    return (size(node.left) + size(node.right)) + scan_count(node.left) + scan_count(node.right)


def trace_scan(node):
    """What valid_scan looks at, node by node, in call order: (path, val, left numbers, right numbers).
    The path is "" for the root, then L or R per step down. Only real nodes are recorded."""
    events = []

    def go(n, path):
        if n is None:
            return
        events.append((path, n.val, values(n.left), values(n.right)))
        go(n.left, path + "L")
        go(n.right, path + "R")

    go(node, "")
    return events


def trace_range(node):
    """What valid does, in order, for real nodes only (an empty spot returns True at once).
    ("call", path, val, lo, hi) when a call starts, ("return", path, val, result) when it ends.
    Mirrors valid line for line, including the early exits."""
    events = []

    def go(n, lo, hi, path):
        if n is None:
            return True
        events.append(("call", path, n.val, lo, hi))
        if not lo < n.val < hi:
            res = False
        elif not go(n.left, lo, n.val, path + "L"):
            res = False
        else:
            res = go(n.right, n.val, hi, path + "R")
        events.append(("return", path, n.val, res))
        return res

    return go(node, -inf, inf, ""), events


def trace_inorder(node):
    """What valid_inorder does: ("push", val) for each node put on the stack, ("pop", val, prev, ok) for
    each node taken off and compared with the last number. Stops at the first failure."""
    events = []
    stack, prev, n = [], -inf, node
    while stack or n:
        while n:
            stack.append(n)
            events.append(("push", n.val))
            n = n.left
        n = stack.pop()
        ok = n.val > prev
        events.append(("pop", n.val, prev, ok))
        if not ok:
            return False, events
        prev = n.val
        n = n.right
    return True, events

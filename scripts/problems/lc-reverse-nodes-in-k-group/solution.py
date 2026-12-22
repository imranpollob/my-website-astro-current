"""LeetCode 25, Reverse Nodes in k-Group: every rung as its own function, plus the traces the figures draw."""


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def build(vals):
    head = None
    for v in reversed(vals):
        head = Node(v, head)
    return head


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


# ---------- Rung 1: pile up k nodes, then pop them. Up to k nodes stored. ----------
def reverse_with_stack(head, k):
    dummy = tail = Node(0)
    while head:
        start, pile = head, []
        while head and len(pile) < k:
            pile.append(head)
            head = head.next
        if len(pile) < k:
            tail.next = start
            return dummy.next
        while pile:
            tail.next = pile.pop()
            tail = tail.next
    tail.next = None
    return dummy.next


# ---------- Shared helpers ----------
def step_ahead(node, k):
    while node and k > 0:
        node = node.next
        k -= 1
    return node


def flip(first, after):
    prev, curr = after, first
    while curr is not after:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt


# ---------- Rung 2: flip one group, let a new call fix the rest. One open call per group. ----------
def reverse_recursive(head, k):
    last = step_ahead(head, k - 1)
    if last is None:
        return head
    after = last.next
    flip(head, after)
    head.next = reverse_recursive(after, k)
    return last


# ---------- Rung 3: one loop, a few pointers. ----------
def reverse_k_group(head, k):
    dummy = Node(0, head)
    before = dummy
    while last := step_ahead(before, k):
        first, after = before.next, last.next
        flip(first, after)
        before.next = last
        before = first
    return dummy.next


# ---------- The usual bug: no count, so the short group at the end is flipped too. ----------
def reverse_without_count(head, k):
    dummy = Node(0, head)
    before = dummy
    while before.next:
        first = before.next
        prev, curr, left = None, first, k
        while curr and left:
            nxt = curr.next
            curr.next = prev
            prev = curr
            curr = nxt
            left -= 1
        before.next = prev
        first.next = curr
        before = first
    return dummy.next


# ---------- Traces for the figures ----------
def trace_loop(vals, k):
    """One dict per full group: the four named nodes, each arrow flipped, and the whole list afterwards."""
    dummy = Node("dummy", build(vals))
    before, rounds = dummy, []
    while last := step_ahead(before, k):
        first, after = before.next, last.next
        old, cur = [], first
        while cur is not after:
            old.append(cur)
            cur = cur.next
        flip(first, after)
        flips = [(n.val, n.next.val if n.next else None) for n in old]
        before.next = last
        rounds.append({"before": before.val, "first": first.val, "last": last.val,
                       "after": after.val if after else None, "flips": flips, "list": to_list(dummy.next)})
        before = first
    left = to_list(before.next)
    return rounds, before.val, left


def trace_stack(vals, k):
    """Events in order: ('push', value, nodes on the pile), ('pop', value, left) and ('keep', value) for a short pile."""
    ev, i = [], 0
    while i < len(vals):
        pile = []
        while i < len(vals) and len(pile) < k:
            pile.append(vals[i])
            i += 1
            ev.append(("push", pile[-1], len(pile)))
        if len(pile) < k:
            return ev + [("keep", v) for v in pile]
        while pile:
            v = pile.pop()
            ev.append(("pop", v, len(pile)))
    return ev


def trace_flip(vals, k):
    """(prev, curr) before each step of flip on the first group, and the arrow each step sets."""
    head = build(vals)
    after = step_ahead(head, k)
    prev, curr, out = after, head, []
    while curr is not after:
        out.append((prev.val, curr.val, (curr.val, prev.val)))
        nxt = curr.next
        curr.next = prev
        prev, curr = curr, nxt
    return out, (prev.val, curr.val)


def trace_recursive(vals, k):
    """Events in order: ('call', head) going down, then ('return', new head) coming back."""
    ev = []

    def go(head):
        ev.append(("call", head.val if head else None))
        last = step_ahead(head, k - 1)
        if last is None:
            ev.append(("return", head.val if head else None))
            return head
        after = last.next
        flip(head, after)
        head.next = go(after)
        ev.append(("return", last.val))
        return last

    return ev, to_list(go(build(vals)))


def calls_open(n, k):
    """Most calls open at once in reverse_recursive: one per full group, plus the last one that stops."""
    return n // k + 1


def pile_size(n, k):
    """Most nodes the pile holds at once."""
    return min(n, k)

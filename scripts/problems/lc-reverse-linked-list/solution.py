class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reverse_copy(head):
    """Rung 1, the obvious way: copy every value, then write them back backwards."""
    vals = []
    node = head
    while node:
        vals.append(node.val)
        node = node.next
    node = head
    while node:
        node.val = vals.pop()
        node = node.next
    return head


def reverse_list(head):
    """Rung 2, the best way: flip each arrow while walking, with three pointers."""
    prev, curr = None, head
    while curr:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt
    return prev


def reverse_recursive(head):
    """Rung 3, the follow up: each call reverses the rest, then fixes one arrow."""
    if not head or not head.next:
        return head
    new_head = reverse_recursive(head.next)
    head.next.next = head
    head.next = None
    return new_head


def build(vals):
    """A list of fresh nodes holding vals, and its head (None for an empty list)."""
    nodes = [Node(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes[0] if nodes else None


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def trace_loop(head):
    """Every step of the loop: (value of curr, value of the new prev) and the arrow flipped, as (from value, to value or None)."""
    events = []
    prev, curr = None, head
    while curr:
        nxt = curr.next
        curr.next = prev
        events.append((curr.val, prev.val if prev else None))
        prev = curr
        curr = nxt
    return events


def trace_calls(head):
    """The recursive walk. ('call', val) going down, ('base', val) at the last node,
    ('fix', val) when a call fixes the arrow between its node and the next one, coming back up."""
    events = []

    def go(node):
        events.append(("call", node.val))
        if not node.next:
            events.append(("base", node.val))
            return node
        new_head = go(node.next)
        node.next.next = node
        node.next = None
        events.append(("fix", node.val))
        return new_head

    if not head:
        return events
    go(head)
    return events

class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def has_cycle_set(head):
    seen = set()
    node = head
    while node:
        if node in seen:
            return True
        seen.add(node)
        node = node.next
    return False


def has_cycle_count(head, limit):
    steps = 0
    node = head
    while node:
        steps += 1
        if steps > limit:
            return True
        node = node.next
    return False


def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def build(vals, pos=-1):
    """A list of nodes holding vals. The tail points to node pos, or to nothing if pos is -1."""
    nodes = [Node(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


def trace(head):
    """Every step of the fast and slow walk, as (slow value, fast value) with None for the end."""
    events = []
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        events.append((slow.val, fast.val if fast else None))
        if slow is fast:
            return events, True
    return events, False

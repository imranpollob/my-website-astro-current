"""Remove Nth Node From End of List (LeetCode 19). Every rung is its own function.

The code card shows remove_nth_from_end line for line.
Index 0 in the traces is the spare node in front of the list; nodes are 1 to size.
"""


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def build(vals):
    head = None
    for v in reversed(vals):
        head = ListNode(v, head)
    return head


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def remove_brute(head, n):
    """Reference: put every node in an array, then unlink by index."""
    nodes = []
    node = head
    while node:
        nodes.append(node)
        node = node.next
    k = len(nodes) - n
    if k == 0:
        return head.next
    nodes[k - 1].next = nodes[k].next
    return head


def remove_two_pass(head, n):
    spare = ListNode(0, head)
    size = 0
    node = head
    while node:
        size += 1
        node = node.next
    node = spare
    for _ in range(size - n):
        node = node.next
    node.next = node.next.next
    return spare.next


def remove_nth_from_end(head, n):
    spare = ListNode(0, head)
    back = front = spare
    for _ in range(n):
        front = front.next
    while front.next:
        front = front.next
        back = back.next
    back.next = back.next.next
    return spare.next


def two_pass_trace(size, n):
    """What the obvious-way animation shows: the counter in pass one, then the steps of pass two."""
    count = list(range(1, size + 1))              # pass one: node k is counted as k
    walk = list(range(1, size - n + 1))           # pass two: stands on nodes 1 .. size - n
    return {"counts": count, "walk": walk, "stop": size - n, "target": size - n + 1}


def gap_trace(size, n):
    """What the key-idea walk shows: (front, back) after each move. Index 0 is the spare node."""
    front = back = 0
    head_start = [(0, 0)]
    for _ in range(n):
        front += 1
        head_start.append((front, back))
    together = []
    while front < size:                            # front.next exists
        front += 1
        back += 1
        together.append((front, back))
    return {"head_start": head_start, "together": together, "end": (front, back), "target": back + 1}

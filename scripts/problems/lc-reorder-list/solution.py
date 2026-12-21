class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reorder_walk(head):
    """Rung 1, the obvious way: walk to the last node, cut it off and splice it in, round after round."""
    cur = head
    while cur and cur.next and cur.next.next:
        before_tail = cur
        while before_tail.next.next:
            before_tail = before_tail.next
        tail = before_tail.next
        before_tail.next = None
        tail.next = cur.next
        cur.next = tail
        cur = tail.next


def reorder_array(head):
    """Rung 2: keep every node in an array, then link from both ends."""
    if not head:
        return
    nodes = []
    cur = head
    while cur:
        nodes.append(cur)
        cur = cur.next
    i, j = 0, len(nodes) - 1
    while i < j:
        nodes[i].next = nodes[j]
        i += 1
        if i == j:
            break
        nodes[j].next = nodes[i]
        j -= 1
    nodes[i].next = None


def find_middle(head):
    slow, fast = head, head.next
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow


def reverse_list(head):
    prev = None
    while head:
        nxt = head.next
        head.next = prev
        prev = head
        head = nxt
    return prev


def weave(a, b):
    while b:
        an, bn = a.next, b.next
        a.next = b
        b.next = an
        a, b = an, bn


def reorder_list(head):
    """Rung 3, the best way: find the middle, flip the back half, weave the halves."""
    if not head or not head.next:
        return
    middle = find_middle(head)
    second = reverse_list(middle.next)
    middle.next = None
    weave(head, second)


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


def trace_walk(head):
    """Rung 1 round by round: (value of the node we splice after, value of the tail we move, the whole list afterwards)."""
    events = []
    cur = head
    while cur and cur.next and cur.next.next:
        before_tail = cur
        while before_tail.next.next:
            before_tail = before_tail.next
        tail = before_tail.next
        before_tail.next = None
        tail.next = cur.next
        cur.next = tail
        events.append((cur.val, tail.val, to_list(head)))
        cur = tail.next
    return events


def round_hops(head):
    """Rung 1: per round, how many arrows are followed from the splice point to the tail (the repeated work)."""
    rounds = []
    cur = head
    while cur and cur.next and cur.next.next:
        hops = 0
        tail = cur
        while tail.next:
            tail = tail.next
            hops += 1
        before_tail = cur
        while before_tail.next.next:
            before_tail = before_tail.next
        before_tail.next = None
        tail.next = cur.next
        cur.next = tail
        rounds.append(hops)
        cur = tail.next
    return rounds


def walk_hops(head):
    return sum(round_hops(head))


def walk_hops_formula(n):
    """The same total without running it: a round starting on m nodes follows m minus 1 arrows."""
    total, m = 0, n
    while m >= 3:
        total += m - 1
        m -= 2
    return total


def trace_array(head):
    """Rung 2: the arrows set, in order, as (from value, to value or None)."""
    nodes = []
    cur = head
    while cur:
        nodes.append(cur)
        cur = cur.next
    events = []
    i, j = 0, len(nodes) - 1
    while i < j:
        nodes[i].next = nodes[j]
        events.append((nodes[i].val, nodes[j].val))
        i += 1
        if i == j:
            break
        nodes[j].next = nodes[i]
        events.append((nodes[j].val, nodes[i].val))
        j -= 1
    nodes[i].next = None
    events.append((nodes[i].val, None))
    return events


def trace_middle(head):
    """The middle search: (slow value, fast value or None) at the start and after every step, then the middle's value."""
    slow, fast = head, head.next
    steps = [(slow.val, fast.val if fast else None)]
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        steps.append((slow.val, fast.val if fast else None))
    return steps, slow.val


def trace_flip(head):
    """The flip of the back half: (value of the node fixed, value it now points at or None)."""
    events = []
    prev = None
    while head:
        nxt = head.next
        head.next = prev
        events.append((head.val, prev.val if prev else None))
        prev = head
        head = nxt
    return events


def trace_weave(a, b):
    """The weave: per round (value of a, value of b, arrow a to b, arrow b to the next a value or None)."""
    events = []
    while b:
        an, bn = a.next, b.next
        a.next = b
        b.next = an
        events.append((a.val, b.val, an.val if an else None, bn.val if bn else None))
        a, b = an, bn
    return events


def split_halves(vals):
    """The two halves the middle search produces, the back one already flipped."""
    head = build(vals)
    if not head or not head.next:
        return to_list(head), []
    middle = find_middle(head)
    second = reverse_list(middle.next)
    middle.next = None
    return to_list(head), to_list(second)

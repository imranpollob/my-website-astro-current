class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def merge_by_sorting(list1, list2):
    """Rung 1, the obvious way: pile every node into an array, sort it, link the nodes in that order."""
    nodes = []
    for head in (list1, list2):
        while head:
            nodes.append(head)
            head = head.next
    nodes.sort(key=lambda node: node.val)
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes:
        nodes[-1].next = None
    return nodes[0] if nodes else None


def merge_two_lists(list1, list2):
    """Rung 2, the best way: compare the two fronts, link the smaller, and move that list on."""
    dummy = tail = Node(0)
    while list1 and list2:
        if list1.val <= list2.val:
            tail.next = list1
            list1 = list1.next
        else:
            tail.next = list2
            list2 = list2.next
        tail = tail.next
    tail.next = list1 or list2
    return dummy.next


def merge_recursive(list1, list2):
    """A third way, the same idea written as calls: the smaller front leads, the rest merges itself."""
    if not list1 or not list2:
        return list1 or list2
    if list1.val <= list2.val:
        list1.next = merge_recursive(list1.next, list2)
        return list1
    list2.next = merge_recursive(list1, list2.next)
    return list2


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


def trace_merge(vals1, vals2):
    """Every step of merge_two_lists on two lists of values.
    Returns (picks, rest): picks is one (front of list1 or None, front of list2 or None, taken value,
    'one' or 'two') per comparison, and rest is (which list is left, its values), or None when both ran out."""
    list1, list2 = build(vals1), build(vals2)
    picks = []
    while list1 and list2:
        if list1.val <= list2.val:
            picks.append((list1.val, list2.val, list1.val, "one"))
            list1 = list1.next
        else:
            picks.append((list1.val, list2.val, list2.val, "two"))
            list2 = list2.next
    if list1:
        return picks, ("one", to_list(list1))
    if list2:
        return picks, ("two", to_list(list2))
    return picks, None


def count_comparisons(vals1, vals2):
    """How many times merge_two_lists compares two fronts."""
    return len(trace_merge(vals1, vals2)[0])

from heapq import heappop, heappush


class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def merge_by_sorting(lists):
    """The check, not a rung: pile every node into an array, sort it, link the nodes in that order."""
    nodes = []
    for head in lists:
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
    """Part 1 of this playlist: compare the two fronts, link the smaller, and move that list on."""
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


def merge_one_at_a_time(lists):
    """Rung 1, the obvious way: merge each list into the result so far."""
    result = None
    for head in lists:
        result = merge_two_lists(result, head)
    return result


def merge_k_lists(lists):
    """Rung 2, the best way: keep every list's front in a min-heap, pop the smallest, push its next."""
    heap = []
    for i, node in enumerate(lists):
        if node:
            heappush(heap, (node.val, i, node))
    dummy = tail = Node(0)
    while heap:
        _, i, node = heappop(heap)
        tail.next = node
        tail = node
        node = node.next
        if node:
            heappush(heap, (node.val, i, node))
    return dummy.next


def merge_in_pairs(lists):
    """Rung 3, another way: merge the lists in pairs, so each round halves how many are left."""
    lists = list(lists)
    if not lists:
        return None
    while len(lists) > 1:
        paired = []
        for j in range(0, len(lists), 2):
            if j + 1 < len(lists):
                paired.append(merge_two_lists(lists[j], lists[j + 1]))
            else:
                paired.append(lists[j])
        lists = paired
    return lists[0]


# ---------- helpers for tests and figures ----------
def build(vals):
    """A list of fresh nodes holding vals, and its head (None for an empty list)."""
    nodes = [Node(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes[0] if nodes else None


def build_all(vals_lists):
    return [build(v) for v in vals_lists]


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def trace_heap(vals_lists):
    """Every step of merge_k_lists on lists of values.
    Returns one (popped value, its list index, pushed value or None, heap after the step as a sorted
    list of (value, list index)) per pop. The heap logic is the same as merge_k_lists."""
    lists = build_all(vals_lists)
    heap = []
    for i, node in enumerate(lists):
        if node:
            heappush(heap, (node.val, i, node))
    steps = []
    while heap:
        val, i, node = heappop(heap)
        node = node.next
        pushed = None
        if node:
            heappush(heap, (node.val, i, node))
            pushed = node.val
        steps.append((val, i, pushed, sorted((v, j) for v, j, _ in heap)))
    return steps


def two_comparisons(list1, list2):
    """How many times merge_two_lists compares two fronts (it stops when one list runs out)."""
    n = 0
    while list1 and list2:
        n += 1
        if list1.val <= list2.val:
            list1 = list1.next
        else:
            list2 = list2.next
    return n


def trace_one_at_a_time(vals_lists):
    """The result after each merge of merge_one_at_a_time, and the comparisons each merge made."""
    result, out = [], []
    for vals in vals_lists:
        c = two_comparisons(build(result), build(vals))
        result = to_list(merge_two_lists(build(result), build(vals)))
        out.append((result, c))
    return out


def trace_pairs(vals_lists):
    """The lists left after each round of merge_in_pairs, and the comparisons each round made."""
    lists = [list(v) for v in vals_lists]
    rounds = []
    while len(lists) > 1:
        paired, c = [], 0
        for j in range(0, len(lists), 2):
            if j + 1 < len(lists):
                c += two_comparisons(build(lists[j]), build(lists[j + 1]))
                paired.append(to_list(merge_two_lists(build(lists[j]), build(lists[j + 1]))))
            else:
                paired.append(lists[j])
        lists = paired
        rounds.append((lists, c))
    return rounds


class Counted:
    """A heap entry that counts every comparison the heap makes."""
    count = 0

    def __init__(self, entry):
        self.entry = entry

    def __lt__(self, other):
        Counted.count += 1
        return self.entry < other.entry


def heap_comparisons(vals_lists):
    """How many comparisons the heap makes in merge_k_lists on these lists."""
    lists = build_all(vals_lists)
    Counted.count = 0
    heap = []
    for i, node in enumerate(lists):
        if node:
            heappush(heap, Counted((node.val, i, node)))
    while heap:
        _, i, node = heappop(heap).entry
        node = node.next
        if node:
            heappush(heap, Counted((node.val, i, node)))
    return Counted.count


def one_at_a_time_comparisons(vals_lists):
    """How many front comparisons merge_one_at_a_time makes, merging in place (fast enough for big inputs)."""
    result, total = None, 0
    for head in build_all(vals_lists):
        total += two_comparisons(result, head)
        result = merge_two_lists(result, head)
    return total


def pairs_comparisons(vals_lists):
    return sum(c for _, c in trace_pairs(vals_lists))

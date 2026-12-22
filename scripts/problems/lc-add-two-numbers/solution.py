"""LeetCode 2: Add Two Numbers. Each list holds one number, one digit per node, ones digit first."""


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def add_by_converting(l1, l2):
    """Rung 1, the obvious way: turn each chain into an integer, add, and cut the sum into digits.
    It leans on Python's unlimited integers: a 64-bit integer cannot hold 100 digits."""
    return to_chain(to_number(l1) + to_number(l2))


def to_number(head):
    number, place = 0, 1
    while head:
        number += head.val * place
        place *= 10
        head = head.next
    return number


def to_chain(number):
    dummy = tail = ListNode(0)
    while True:
        tail.next = ListNode(number % 10)
        tail = tail.next
        number //= 10
        if number == 0:
            return dummy.next


def add_two_numbers(l1, l2):
    """Rung 2, the best way: walk both chains together, one digit at a time, with a carry."""
    dummy = tail = ListNode(0)
    carry = 0
    while l1 or l2 or carry:
        a = l1.val if l1 else 0
        b = l2.val if l2 else 0
        total = a + b + carry
        tail.next = ListNode(total % 10)
        tail = tail.next
        carry = total // 10
        l1 = l1.next if l1 else None
        l2 = l2.next if l2 else None
    return dummy.next


def build(digits):
    """A chain holding the digits in order, and its head (None for no digits)."""
    nodes = [ListNode(d) for d in digits]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes[0] if nodes else None


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def trace_add(digits1, digits2):
    """Every turn of add_two_numbers: (digit of list one or None, digit of list two or None,
    carry coming in, total, digit written, carry going out)."""
    l1, l2 = build(digits1), build(digits2)
    carry, steps = 0, []
    while l1 or l2 or carry:
        a = l1.val if l1 else None
        b = l2.val if l2 else None
        total = (a or 0) + (b or 0) + carry
        steps.append((a, b, carry, total, total % 10, total // 10))
        carry = total // 10
        l1 = l1.next if l1 else None
        l2 = l2.next if l2 else None
    return steps

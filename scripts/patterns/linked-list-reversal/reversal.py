class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def reverse(head):
    prev, curr = None, head
    while curr:
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt
    return prev


def reverse_between(head, left, right):
    dummy = Node(0, head)
    before = dummy
    for _ in range(left - 1):
        before = before.next
    prev, curr = None, before.next
    for _ in range(right - left + 1):
        nxt = curr.next
        curr.next = prev
        prev = curr
        curr = nxt
    before.next.next = curr
    before.next = prev
    return dummy.next


def reverse_with_stack(head):
    """The obvious way: push every node, then pop them to relink."""
    stack = []
    while head:
        stack.append(head)
        head = head.next
    dummy = tail = Node(0)
    while stack:
        tail.next = stack.pop()
        tail = tail.next
    tail.next = None
    return dummy.next

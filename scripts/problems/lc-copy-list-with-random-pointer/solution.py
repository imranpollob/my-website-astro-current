"""Three ways to deep-copy a list with random links."""


class Node:
    def __init__(self, val=0, next=None, random=None):
        self.val, self.next, self.random = val, next, random


def copy_by_scanning(head):
    dummy = Node()
    tail = dummy
    original = head
    while original:
        tail.next = Node(original.val)
        tail = tail.next
        original = original.next
    original, clone = head, dummy.next
    while original:
        if original.random:
            probe, target = head, dummy.next
            while probe is not original.random:
                probe, target = probe.next, target.next
            clone.random = target
        original, clone = original.next, clone.next
    return dummy.next


def copy_with_map(head):
    copies = {None: None}
    node = head
    while node:
        copies[node] = Node(node.val)
        node = node.next
    node = head
    while node:
        copies[node].next = copies[node.next]
        copies[node].random = copies[node.random]
        node = node.next
    return copies[head]


def copy_interleaved(head):
    node = head
    while node:
        node.next = Node(node.val, node.next)
        node = node.next.next
    node = head
    while node:
        node.next.random = node.random.next if node.random else None
        node = node.next.next
    node = head
    copy_head = head.next if head else None
    while node:
        clone = node.next
        node.next = clone.next
        clone.next = node.next.next if node.next else None
        node = node.next
    return copy_head

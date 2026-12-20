import random
from reversal import Node, reverse, reverse_between, reverse_with_stack


def build(vals):
    head = None
    for v in reversed(vals):
        head = Node(v, head)
    return head


def to_list(head, limit=1000):
    out = []
    while head:
        out.append(head.val)
        head = head.next
        assert len(out) <= limit, "cycle"
    return out


def nodes(head):
    out = []
    while head:
        out.append(head)
        head = head.next
    return out


def test_example():
    assert to_list(reverse(build([3, 7, 2, 9, 5]))) == [5, 9, 2, 7, 3]
    assert to_list(reverse_between(build([3, 7, 2, 9, 5]), 2, 4)) == [3, 9, 2, 7, 5]
    assert to_list(reverse_with_stack(build([3, 7, 2, 9, 5]))) == [5, 9, 2, 7, 3]


def test_edges():
    assert reverse(None) is None
    assert to_list(reverse(build([4]))) == [4]
    assert to_list(reverse_between(build([4]), 1, 1)) == [4]
    assert to_list(reverse_between(build([1, 2]), 1, 2)) == [2, 1]
    assert to_list(reverse_between(build([1, 2, 3]), 1, 3)) == [3, 2, 1]
    assert to_list(reverse_between(build([1, 2, 3]), 2, 2)) == [1, 2, 3]
    assert reverse_with_stack(None) is None


def test_in_place_same_nodes():
    head = build([3, 7, 2, 9, 5])
    before = {id(n) for n in nodes(head)}
    after = reverse(head)
    assert {id(n) for n in nodes(after)} == before


def test_random_against_brute():
    rng = random.Random(7)
    for _ in range(3000):
        vals = [rng.randint(-50, 50) for _ in range(rng.randint(0, 15))]
        assert to_list(reverse(build(vals))) == vals[::-1]
        assert to_list(reverse_with_stack(build(vals))) == vals[::-1]
        if vals:
            l = rng.randint(1, len(vals))
            r = rng.randint(l, len(vals))
            exp = vals[:l - 1] + vals[l - 1:r][::-1] + vals[r:]
            head = build(vals)
            ids = {id(n) for n in nodes(head)}
            got = reverse_between(head, l, r)
            assert to_list(got) == exp
            assert {id(n) for n in nodes(got)} == ids


def trace_reverse(vals):
    """Each step: (curr value, value its arrow now points to, prev after, curr after)."""
    head = build(vals)
    prev, curr, steps = None, head, []
    while curr:
        nxt = curr.next
        curr.next = prev
        steps.append((curr.val, prev.val if prev else None, curr.val, nxt.val if nxt else None))
        prev = curr
        curr = nxt
    return steps, prev


def test_walk_trace():
    # the walk card: five flips, then prev holds 5 and curr is None
    steps, prev = trace_reverse([3, 7, 2, 9, 5])
    assert steps == [(3, None, 3, 7), (7, 3, 7, 2), (2, 7, 2, 9), (9, 2, 9, 5), (5, 9, 5, None)]
    assert prev.val == 5


def test_sublist_trace():
    # the sub-list cards: before stops on 3; flips 7->None, 2->7, 9->2; prev 9, curr 5; stitch 7->5, 3->9
    head = build([3, 7, 2, 9, 5])
    dummy = Node(0, head)
    before = dummy
    for _ in range(2 - 1):
        before = before.next
    assert before.val == 3
    prev, curr, flips = None, before.next, []
    for _ in range(4 - 2 + 1):
        nxt = curr.next
        curr.next = prev
        flips.append((curr.val, prev.val if prev else None))
        prev = curr
        curr = nxt
    assert flips == [(7, None), (2, 7), (9, 2)]
    assert (prev.val, curr.val) == (9, 5)
    old_front = before.next
    assert old_front.val == 7
    before.next.next = curr
    before.next = prev
    assert to_list(dummy.next) == [3, 9, 2, 7, 5]


def test_k_group_and_palindrome_examples():
    # the "where it shows up" panels: k = 3 groups, and reversing the second half
    vals = [1, 2, 3, 4, 5, 6]
    assert [x for i in range(0, 6, 3) for x in vals[i:i + 3][::-1]] == [3, 2, 1, 6, 5, 4]
    head = build([1, 2, 3, 2, 1])
    ns = nodes(head)
    second = reverse(ns[3])
    ns[2].next = None
    assert to_list(head)[:2] == to_list(second) == [1, 2]

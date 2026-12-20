import random
from fast_slow import Node, has_cycle, middle, cycle_start


def build(vals, pos=-1):
    """Linked list of vals; the last node links back to index pos (-1: no loop)."""
    nodes = [Node(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return (nodes[0] if nodes else None), nodes


def brute_first_repeat(head):
    seen, node = set(), head
    while node:
        if id(node) in seen:
            return node
        seen.add(id(node))
        node = node.next
    return None


EX = list("ABCDEFG")


def test_example():
    head, nodes = build(EX, 2)
    assert has_cycle(head)
    assert cycle_start(head) is nodes[2]
    head, nodes = build(EX)
    assert not has_cycle(head)
    assert middle(head) is nodes[3]


def test_edges():
    assert not has_cycle(None) and middle(None) is None and cycle_start(None) is None
    head, nodes = build(["A"])
    assert not has_cycle(head) and middle(head) is head
    head, nodes = build(["A"], 0)
    assert has_cycle(head) and cycle_start(head) is head
    head, nodes = build(["A", "B"], 0)
    assert has_cycle(head) and cycle_start(head) is head
    head, nodes = build(["A", "B"])
    assert middle(head) is nodes[1]  # even count: the second middle


def test_random_against_brute():
    rng = random.Random(3)
    for _ in range(5000):
        n = rng.randint(0, 15)
        pos = rng.randint(-1, n - 1) if n else -1
        if rng.random() < 0.3:
            pos = -1
        head, nodes = build(list(range(n)), pos)
        rep = brute_first_repeat(head)
        assert has_cycle(head) == (rep is not None)
        assert cycle_start(head) is rep
        if pos < 0:
            assert middle(head) is (nodes[n // 2] if n else None)


def test_slow_steps_at_most_n():
    # the cost card: slow takes at most n steps before the pointers meet or fast ends
    rng = random.Random(4)
    for _ in range(3000):
        n = rng.randint(1, 30)
        pos = rng.randint(-1, n - 1)
        head, _ = build(list(range(n)), pos)
        slow = fast = head
        steps = 0
        while fast and fast.next:
            slow, fast = slow.next, fast.next.next
            steps += 1
            if slow is fast:
                break
        assert steps <= n


def trace(head):
    slow = fast = head
    out = [(slow.val, fast.val)]
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        out.append((slow.val, fast.val))
        if slow is fast:
            break
    return out


def test_trace_loop():
    head, _ = build(EX, 2)
    assert trace(head) == [("A", "A"), ("B", "C"), ("C", "E"), ("D", "G"), ("E", "D"), ("F", "F")]


def test_trace_gap():
    # how far fast is behind slow, going forward round the loop C D E F G
    loop = "CDEFG"
    gaps = [(loop.index(s) - loop.index(f)) % 5 for s, f in trace(build(EX, 2)[0])[2:]]
    assert gaps == [3, 2, 1, 0]


def test_trace_no_loop():
    head, _ = build(EX)
    assert trace(head) == [("A", "A"), ("B", "C"), ("C", "E"), ("D", "G")]


def test_trace_loop_start():
    head, nodes = build(EX, 2)
    slow, fast = nodes[0], nodes[5]  # after meeting at F, slow goes back to the head
    out = [(slow.val, fast.val)]
    while slow is not fast:
        slow, fast = slow.next, fast.next
        out.append((slow.val, fast.val))
    assert out == [("A", "F"), ("B", "G"), ("C", "C")]

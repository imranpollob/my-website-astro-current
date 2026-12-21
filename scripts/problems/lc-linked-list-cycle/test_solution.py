import random

from solution import Node, build, has_cycle, has_cycle_count, has_cycle_set, trace

MAX_NODES = 10_000


def brute(head, n):
    # straight from the statement: a node is reached again when we follow next
    # more than n times without running out of nodes
    node, count = head, 0
    while node is not None and count <= n:
        node = node.next
        count += 1
    return node is not None


def check(vals, pos, want):
    head = build(vals, pos)
    n = len(vals)
    assert brute(head, n) == want
    assert has_cycle_set(head) is want
    assert has_cycle_count(head, n) is want
    assert has_cycle_count(head, MAX_NODES) is want
    assert has_cycle(head) is want


def test_official_examples():
    check([3, 2, 0, -4], 1, True)
    check([1, 2], 0, True)
    check([1], -1, False)


def test_our_examples():
    check([5, 8, 3, 6, 2], 2, True)    # the main walk
    check([7, 1, 9, 4], -1, False)     # the no loop walk
    check([6], 0, True)                # a node that points to itself


def test_edge_cases():
    check([], -1, False)               # empty list
    check([4], -1, False)
    check([4, 4, 4], -1, False)        # equal values, no loop
    check([4, 4, 4], 0, True)
    check([4, 4, 4], 1, True)
    check([4, 4, 4], 2, True)
    check([1, 2], -1, False)
    check([1, 2, 3], 2, True)
    check([1, 2, 3], 0, True)
    check([0, 0], -1, False)


def test_equal_values_are_not_a_loop():
    a, b = Node(4), Node(4)
    a.next = b
    assert has_cycle(a) is False
    assert has_cycle_set(a) is False
    b.next = a
    assert has_cycle(a) is True


def test_big_lists():
    check(list(range(MAX_NODES)), -1, False)
    check(list(range(MAX_NODES)), 0, True)
    check(list(range(MAX_NODES)), MAX_NODES - 1, True)
    check(list(range(MAX_NODES)), 5000, True)


def test_main_walk_trace():
    events, ok = trace(build([5, 8, 3, 6, 2], 2))
    assert ok
    assert events == [(8, 3), (3, 2), (6, 6)]


def test_no_loop_walk_trace():
    events, ok = trace(build([7, 1, 9, 4], -1))
    assert not ok
    assert events == [(1, 9), (9, None)]


def test_self_loop_trace():
    events, ok = trace(build([6], 0))
    assert ok and events == [(6, 6)]  # one node pointing to itself: they meet after one step


def test_odd_length_no_loop_trace():
    events, ok = trace(build([7, 1, 9], -1))
    assert not ok
    assert events == [(1, 9)]


def test_step_counts():
    # slow steps until the meeting: at most tail + loop length, which is the node count
    random.seed(7)
    for _ in range(2000):
        n = random.randint(1, 60)
        pos = random.randint(0, n - 1)
        events, ok = trace(build(list(range(n)), pos))
        assert ok
        assert len(events) <= n  # tail steps to enter the loop, then at most one lap


def test_random_against_brute_force():
    random.seed(150)
    for _ in range(3000):
        n = random.randint(0, 40)
        vals = [random.randint(-5, 5) for _ in range(n)]  # many equal values on purpose
        pos = random.randint(-1, n - 1) if n else -1
        want = pos != -1
        head = build(vals, pos)
        assert brute(head, n) == want
        assert has_cycle_set(head) is want
        assert has_cycle_count(head, n) is want
        assert has_cycle(head) is want

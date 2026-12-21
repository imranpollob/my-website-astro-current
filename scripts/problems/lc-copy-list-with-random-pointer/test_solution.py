import random

from solution import Node, copy_by_scanning, copy_interleaved, copy_with_map


def make_list(values, randoms):
    nodes = [Node(v) for v in values]
    for i, node in enumerate(nodes):
        node.next = nodes[i + 1] if i + 1 < len(nodes) else None
        node.random = nodes[randoms[i]] if randoms[i] is not None else None
    return nodes[0] if nodes else None


def inspect(head):
    nodes = []
    while head:
        assert head not in nodes, 'next cycle'
        nodes.append(head)
        head = head.next
    index = {node: i for i, node in enumerate(nodes)}
    return nodes, [(node.val, index[node.random] if node.random else None) for node in nodes]


def check(values, randoms):
    expected = list(zip(values, randoms))
    for method in (copy_by_scanning, copy_with_map, copy_interleaved):
        head = make_list(values, randoms)
        original_nodes, before = inspect(head)
        cloned = method(head)
        after_nodes, after = inspect(head)
        copied_nodes, got = inspect(cloned)
        assert before == expected == after == got
        assert original_nodes == after_nodes
        assert not set(original_nodes) & set(copied_nodes)


def test_examples_and_edges():
    for values, randoms in [([7, 13, 11, 10, 1], [None, 0, 4, 2, 0]),
                            ([1, 2], [1, 1]), ([3, 3, 3], [None, 0, None]),
                            ([], []), ([5], [0]), ([5], [None]),
                            ([4, 9, 4], [2, 0, 1])]:
        check(values, randoms)


def test_random_cases():
    rng = random.Random(138)
    for _ in range(1500):
        n = rng.randrange(21)
        values = [rng.randrange(-3, 4) for _ in range(n)]
        randoms = [rng.choice([None, *range(n)]) for _ in range(n)]
        head = make_list(values, randoms)
        _, expected = inspect(copy_by_scanning(head))
        assert expected == list(zip(values, randoms))
        check(values, randoms)

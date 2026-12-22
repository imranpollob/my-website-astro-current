import os
import random
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (EX, OFFICIAL, Node, build, chain, copy_by_walking, copy_by_weaving, copy_with_map,  # noqa: E402
                      map_counts, map_trace, to_pairs, walk_steps, walk_trace, woven, worst)

RUNGS = [copy_by_walking, copy_with_map, copy_by_weaving]


def snapshot(head):
    return [(id(t), t.val, id(t.next) if t.next else None, id(t.random) if t.random else None) for t in chain(head)]


def brute_force(head):
    """The reference: write the list out as [value, random index] pairs and build a fresh one."""
    return build(to_pairs(head))


def check(rung, pairs):
    """A strict check by identity: a shared node, a wrong arrow or a changed original fails."""
    head = build(pairs)
    before = snapshot(head)
    out = rung(head)
    assert snapshot(head) == before, "the original list was changed"
    if not pairs:
        assert out is None
        return
    originals = {id(t) for t in chain(head)}
    copies = chain(out)
    ids = {id(t) for t in copies}
    assert len(copies) == len(pairs) and len(ids) == len(pairs), "wrong number of copy nodes"
    assert not (ids & originals), "the copy shares a node with the original"
    for t in copies:
        assert t.random is None or id(t.random) in ids, "a random leaves the copy"
    assert to_pairs(out) == pairs
    assert to_pairs(out) == to_pairs(brute_force(head))


@pytest.mark.parametrize("rung", RUNGS)
def test_official_examples(rung):
    for pairs in OFFICIAL:
        check(rung, pairs)


@pytest.mark.parametrize("rung", RUNGS)
def test_card_example_and_edges(rung):
    for pairs in (EX, [], [[1, None]], [[1, 0]], [[-10000, 1], [10000, 0]], [[5, None]] * 3,
                  [[5, 0], [5, 1], [5, 2]], [[5, 2], [5, 1], [5, 0]]):
        check(rung, [list(p) for p in pairs])


@pytest.mark.parametrize("rung", RUNGS)
def test_largest_size(rung):
    check(rung, worst(1000))
    rng = random.Random(1)
    check(rung, [[rng.randint(-10000, 10000), rng.randrange(1000)] for _ in range(1000)])


@pytest.mark.parametrize("rung", RUNGS)
def test_random_lists(rung):
    rng = random.Random(138)
    for _ in range(3000):
        n = rng.randrange(0, 12)
        pairs = [[rng.randrange(-3, 4), rng.choice([None] + list(range(n)))] for _ in range(n)]
        check(rung, pairs)


def test_the_checker_catches_bad_copies():
    with pytest.raises(AssertionError):
        check(lambda head: head, EX)                                   # the same list is not a copy

    def points_back(head):                                             # a copy whose random aims at an original
        out = build(to_pairs(head))
        out.random = head.random
        return out

    with pytest.raises(AssertionError):
        check(points_back, EX)


def test_values_cannot_name_a_node():
    head = build(EX)
    nodes = chain(head)
    assert nodes[0].val == nodes[2].val == 7 and nodes[0] is not nodes[2]
    assert len({nodes[0]: 1, nodes[2]: 2}) == 2                        # keyed by node, not by value


def test_walk_trace_on_the_cards():
    assert walk_trace(EX) == [(0, 2, 2), (1, None, 0), (2, 2, 2), (3, 1, 1)]
    assert walk_steps(EX) == 5


def test_map_trace_on_the_cards():
    assert map_trace(EX) == [("make", 0), ("make", 1), ("make", 2), ("make", 3),
                             ("wire", 0, 1, 2), ("wire", 1, 2, None), ("wire", 2, 3, 2), ("wire", 3, None, 1)]


def test_woven_list_on_the_cards():
    assert woven(EX) == [(7, False), (7, True), (3, False), (3, True), (7, False), (7, True), (5, False), (5, True)]
    head = build(EX)
    node = head
    while node:
        node.next = Node(node.val, node.next)
        node = node.next.next
    all_ = chain(head)
    originals, copies = all_[0::2], all_[1::2]
    for i, (_, r) in enumerate(EX):
        assert originals[i].next is copies[i]                          # the copy is one step ahead
        if r is not None:
            assert originals[i].random.next is copies[r]               # so random, then next, lands on the right copy


def test_cost_numbers_at_the_real_limit():
    assert walk_steps(worst(1000)) == 999_000                          # the number on the cost card
    assert map_counts(worst(1000)) == (1000, 2000)                     # 1,000 entries, 2,000 look-ups
    assert map_counts(EX) == (4, 8)

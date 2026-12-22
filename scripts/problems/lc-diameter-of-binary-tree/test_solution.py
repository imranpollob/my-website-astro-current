"""Tests for LeetCode 543. The oracle is a search from every node over undirected links, which shares
no idea with the rungs: it never adds two depths."""
import random
import sys

import pytest

from solution import (EXAMPLE, Node, all_nodes, build, chain, depth, diameter, diameter_counts_nodes,
                      diameter_every_top, diameter_pass_both, diameter_root_only, diameter_stack, every_top_table,
                      example, measure_steps_line, measure_visits, trace)

RUNGS = [diameter_every_top, diameter, diameter_stack]


def diameter_oracle(root):
    links = {n: [] for n in all_nodes(root)}
    for n in list(links):
        for kid in (n.left, n.right):
            if kid:
                links[n].append(kid)
                links[kid].append(n)
    best = 0
    for start in links:
        dist = {start: 0}
        queue = [start]
        for n in queue:
            for m in links[n]:
                if m not in dist:
                    dist[m] = dist[n] + 1
                    queue.append(m)
        best = max(best, max(dist.values()))
    return best


def random_tree(rng, size):
    """A random shape: each new node goes into a random empty spot. A bias makes some trees long."""
    if size == 0:
        return None
    root = Node(rng.randint(-100, 100))
    spots = [(root, "left"), (root, "right")]
    skew = rng.random()
    for _ in range(size - 1):
        i = len(spots) - 1 - rng.randrange(min(2, len(spots))) if rng.random() < skew else rng.randrange(len(spots))
        parent, side = spots.pop(i)
        kid = Node(rng.randint(-100, 100))
        setattr(parent, side, kid)
        spots += [(kid, "left"), (kid, "right")]
    return root


@pytest.mark.parametrize("fn", RUNGS + [diameter_oracle])
@pytest.mark.parametrize("level, want", [
    ([1, 2, 3, 4, 5], 3),            # official example 1
    ([1, 2], 1),                     # official example 2
    ([7], 0),                        # a lone node has no links
    ([-100, -100, -100], 2),         # values never matter
    (EXAMPLE, 6),                    # the short's example
])
def test_fixed(fn, level, want):
    assert fn(build(level)) == want


@pytest.mark.parametrize("fn", RUNGS)
def test_random_against_the_oracle(fn):
    rng = random.Random(543)
    for _ in range(3000):
        root = random_tree(rng, rng.randint(0, 24))
        assert fn(root) == diameter_oracle(root)


def test_the_example_as_the_cards_tell_it():
    root = example()
    values = [n.val for n in all_nodes(root)]
    assert len(values) == len(set(values)) == 9
    assert (depth(root.left), depth(root.right)) == (4, 1)
    assert diameter_root_only(root) == 5 < diameter(root) == 6
    # exactly one path has six links: ninety to seventy
    table = every_top_table(root)
    assert [row for row in table if row[3] == 6] == [(30, 3, 3, 6)]
    assert [row[0] for row in table] == [50, 30, 20, 10, 90, 40, 60, 70, 80]
    assert table[:3] == [(50, 4, 1, 5), (30, 3, 3, 6), (20, 2, 0, 2)]
    assert measure_visits(root)[90] == 4
    assert sum(measure_visits(root).values()) == 20


def test_the_walk_trace():
    events = trace(example())
    assert [e[1] for e in events if e[0] == "call"] == [50, 30, 20, 10, 90, 40, 60, 70, 80]
    assert [e[1:] for e in events if e[0] == "return"] == [
        # value, left, right, links through, passed up, best so far
        (90, 0, 0, 0, 1, 0), (10, 1, 0, 1, 2, 1), (20, 2, 0, 2, 3, 2),
        (70, 0, 0, 0, 1, 2), (60, 0, 1, 1, 2, 2), (40, 0, 2, 2, 3, 2),
        (30, 3, 3, 6, 4, 6), (80, 0, 0, 0, 1, 6), (50, 4, 1, 5, 5, 6),
    ]


def test_the_bugs_fail():
    assert diameter_counts_nodes(example()) == 7
    assert diameter_counts_nodes(build([7])) == 1
    assert diameter_pass_both(example()) == 8


def test_cost_card_numbers():
    for n in (1, 2, 5, 50, 300):
        assert sum(measure_visits(chain(n)).values()) == measure_steps_line(n)
    assert measure_steps_line(10_000) == 49_995_000
    assert 10_000 * 9_999 // 2 == 49_995_000            # pairs of ends, on the rules card
    assert 2 ** 13 - 1 < 10_000 <= 2 ** 14 - 1          # the shortest tree of 10,000 nodes is 14 deep


def test_a_long_line():
    root = chain(10_000)
    assert diameter_stack(root) == 9_999
    with pytest.raises(RecursionError):
        diameter(root)
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(20_000)            # the number the cost card shows
    try:
        assert diameter(root) == 9_999
    finally:
        sys.setrecursionlimit(old)

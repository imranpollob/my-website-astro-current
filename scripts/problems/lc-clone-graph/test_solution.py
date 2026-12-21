import os
import random
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (G2, G5, OFFICIAL, Node, Runaway, build, clone_forgetful, clone_graph, clone_list,  # noqa: E402
                      clone_queue, complete, forgetful_trace, list_scans, list_steps, map_steps, reachable,
                      to_adj, walk_trace)

RUNGS = [clone_list, clone_graph, clone_queue]


def snapshot(root):
    return [(id(t), t.val, [id(u) for u in t.neighbors]) for t in reachable(root)] if root is not None else []


def check(rung, adj):
    """A strict check by identity: a copy that shares a node, or makes two copies of a node, fails."""
    root = build(adj)
    before = snapshot(root)
    out = rung(root)
    assert snapshot(root) == before, "the original graph was changed"
    if not adj:
        assert out is None
        return
    originals = {id(t) for t in reachable(root)}
    copies = reachable(out)
    assert len(copies) == len(adj), "wrong number of copy nodes"
    assert not ({id(t) for t in copies} & originals), "the copy shares a node with the original"
    ids = {id(t) for t in copies}
    assert len(ids) == len(copies)
    assert out.val == 1
    by_val = {t.val: t for t in copies}
    assert sorted(by_val) == list(range(1, len(adj) + 1)), "two copies of one node, or a value is missing"
    for t in copies:
        assert [u.val for u in t.neighbors] == adj[t.val - 1], (t.val, [u.val for u in t.neighbors])
        for u in t.neighbors:
            assert id(u) in ids, "a neighbour is not one of the copies"
            assert u is by_val[u.val], "a value has two copy nodes"
    assert to_adj(out) == adj


def connected_graph(rng, n):
    """A random connected graph on n nodes, no self-loops and no repeated links, neighbours in random order."""
    edges = set()
    order = list(range(1, n + 1))
    rng.shuffle(order)
    for i in range(1, n):
        a, b = order[i], order[rng.randrange(i)]
        edges.add((min(a, b), max(a, b)))
    for _ in range(rng.randrange(0, n + 1)):
        a, b = rng.sample(range(1, n + 1), 2) if n > 1 else (1, 1)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a - 1].append(b)
        adj[b - 1].append(a)
    for nbs in adj:
        rng.shuffle(nbs)
    return adj


@pytest.mark.parametrize("rung", RUNGS)
def test_official_examples(rung):
    for adj in OFFICIAL:
        check(rung, adj)


@pytest.mark.parametrize("rung", RUNGS)
def test_card_examples_and_edges(rung):
    for adj in (G5, G2, [[]], [[2], [1, 3], [2]], [[2, 3], [1, 3], [1, 2]], complete(6)):
        check(rung, adj)


@pytest.mark.parametrize("rung", RUNGS)
def test_a_long_path_of_100(rung):
    n = 100
    adj = [[j for j in (i - 1, i + 1) if 1 <= j <= n] for i in range(1, n + 1)]
    check(rung, adj)


@pytest.mark.parametrize("rung", RUNGS)
def test_complete_graph_of_100(rung):
    check(rung, complete(100))


def test_the_checker_catches_bad_copies():
    adj = G5
    with pytest.raises(AssertionError):
        check(lambda node: node, adj)                       # returning the same graph is not a copy

    def two_copies(node):                                   # a copy where node 1 is copied twice
        a = build(adj)
        b = build(adj)
        a.neighbors[0].neighbors[0] = b
        return a
    with pytest.raises(AssertionError):
        check(two_copies, adj)


def test_random_graphs_all_rungs():
    rng = random.Random(133)
    for k in range(1500):
        n = rng.randrange(1, 13) if k % 10 else rng.randrange(13, 60)
        adj = connected_graph(rng, n)
        for rung in RUNGS:
            check(rung, adj)


def test_rung_zero_never_stops():
    check_ok = clone_forgetful(build([[]]))                 # one node, no links: the only graph it can copy
    assert check_ok.val == 1 and check_ok.neighbors == []
    assert clone_forgetful(None) is None
    rng = random.Random(7)
    for adj in (G2, G5, [[2], [1, 3], [2]], complete(5)):
        with pytest.raises(Runaway):
            clone_forgetful(build(adj), budget=500)
    for _ in range(300):
        adj = connected_graph(rng, rng.randrange(2, 10))
        with pytest.raises(Runaway):
            clone_forgetful(build(adj), budget=300)


def test_forgetful_trace_on_the_cards():
    assert forgetful_trace(G5, 8) == [1, 2, 1, 2, 1, 2, 1, 2]
    assert forgetful_trace(G2, 5) == [1, 2, 1, 2, 1]


def test_walk_trace_on_the_cards():
    t = walk_trace(G5)
    assert t == [
        ("enter", 1, "make"),
        ("enter", 2, "make"),
        ("enter", 1, "found"), ("link", 2, 1),
        ("enter", 4, "make"),
        ("enter", 2, "found"), ("link", 4, 2),
        ("enter", 3, "make"),
        ("enter", 1, "found"), ("link", 3, 1),
        ("enter", 4, "found"), ("link", 3, 4),
        ("done", 3), ("link", 4, 3),
        ("enter", 5, "make"),
        ("enter", 4, "found"), ("link", 5, 4),
        ("done", 5), ("link", 4, 5),
        ("done", 4), ("link", 2, 4),
        ("done", 2), ("link", 1, 2),
        ("enter", 3, "found"), ("link", 1, 3),
        ("done", 1),
    ]
    assert sum(1 for e in t if e[0] == "enter" and e[2] == "make") == 5
    assert sum(1 for e in t if e[0] == "enter" and e[2] == "found") == 6
    assert sum(1 for e in t if e[0] == "link") == 10          # the sum of the neighbour counts
    assert map_steps(G5) == 11


def test_list_scans_on_the_cards():
    scans = list_scans(G5)
    assert scans == [(1, 0, False), (2, 1, False), (1, 1, True), (4, 2, False), (2, 2, True), (3, 3, False),
                     (1, 1, True), (4, 3, True), (5, 4, False), (4, 3, True), (3, 4, True)]
    assert sum(looked for _, looked, _ in scans) == list_steps(G5) == 24


def test_cost_numbers_at_the_real_limit():
    k = complete(100)
    assert map_steps(k) == 1 + 100 * 99                    # one look-up for the start, then one per link end
    assert (map_steps(k), list_steps(k)) == (9901, 499851)  # the numbers on the cost card

import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (LOOP, N, NO_LOOP_SPLIT, OFFICIAL, TOO_FEW, TOO_MANY, TREE, find_steps, search_steps,  # noqa: E402
                      search_trace, union_trace, valid_tree, valid_tree_definition, valid_tree_search,
                      valid_tree_walk)

RUNGS = [valid_tree_search, valid_tree, valid_tree_walk]


def all_agree(n, edges):
    want = valid_tree_definition(n, edges)
    for f in RUNGS:
        assert f(n, [list(e) for e in edges]) == want, (f.__name__, n, edges)
    return want


def test_official_examples():
    for n, edges, want in OFFICIAL:
        assert all_agree(n, edges) == want


def test_edge_cases():
    assert all_agree(1, []) is True            # one town is a tree
    assert all_agree(2, []) is False           # two towns, no road: not connected
    assert all_agree(2, [[0, 1]]) is True
    assert all_agree(2, [[1, 0]]) is True      # a road runs both ways
    assert all_agree(4, [[0, 1], [2, 3]]) is False         # no loop, two groups
    assert all_agree(4, [[0, 1], [1, 2], [2, 0]]) is False  # triangle plus a lone town, n - 1 roads
    assert all_agree(3, [[0, 1], [1, 2], [0, 2]]) is False  # too many
    assert all_agree(5, [[0, 1], [1, 2], [2, 3], [3, 4]]) is True
    assert all_agree(5, [[4, 3], [3, 2], [2, 1], [1, 0]]) is True


def test_card_examples():
    assert all_agree(N, TREE) is True
    assert all_agree(N, LOOP) is False
    assert all_agree(N, TOO_MANY) is False
    assert all_agree(N, TOO_FEW) is False
    n, e = NO_LOOP_SPLIT
    assert all_agree(n, e) is False
    assert len(TREE) == N - 1 and len(LOOP) == N - 1 and len(TOO_MANY) == N and len(TOO_FEW) == N - 2


def test_trace_tree():
    t = union_trace(N, TREE)
    assert [e["parent"] for e in t] == [[0, 0, 2, 3, 4, 5], [0, 0, 2, 2, 4, 5], [0, 0, 0, 2, 4, 5],
                                         [0, 0, 0, 0, 0, 5], [0, 0, 0, 0, 0, 0]]
    assert [e["groups"] for e in t] == [5, 4, 3, 2, 1]
    assert [e["climb_a"] for e in t] == [[0], [2], [1, 0], [3, 0], [4, 0]]
    assert [e["climb_b"] for e in t] == [[1], [3], [3, 2], [4], [5]]
    assert t[2]["ra"] == 0 and t[2]["rb"] == 2
    assert t[3]["halved"] == [(3, 2, 0)]            # the one pointer find shortens
    assert not any(e["same"] for e in t)


def test_trace_loop():
    t = union_trace(N, LOOP)
    assert len(t) == 3 and [e["same"] for e in t] == [False, False, True]
    assert t[2]["climb_a"] == [2, 0] and t[2]["climb_b"] == [0] and t[2]["ra"] == t[2]["rb"] == 0
    assert t[2]["groups"] == 4 and t[2]["parent"] == [0, 0, 0, 3, 4, 5]


def test_search_trace():
    s = search_trace(N, TREE)
    assert [o for _, _, o, _ in s] == [[0], [2], [1, 0], [3, 2, 1, 0], [4, 3, 2, 1, 0]]
    assert not any(f for *_, f in s) and search_steps(N, TREE) == 13
    s = search_trace(N, LOOP)
    assert [o for _, _, o, _ in s] == [[0], [1, 0], [2, 1, 0]] and [f for *_, f in s] == [False, False, True]


def random_tree(n, rng):
    labels = list(range(n))
    rng.shuffle(labels)
    edges = [[labels[rng.randrange(i)], labels[i]] for i in range(1, n)]
    for e in edges:
        if rng.random() < .5:
            e.reverse()
    rng.shuffle(edges)
    return edges


def random_case(rng):
    n = rng.randint(1, 9)
    edges = random_tree(n, rng)
    kind = rng.randrange(6)
    if kind == 1 and edges:                       # drop a road: not connected
        edges.pop(rng.randrange(len(edges)))
    elif kind == 2 and n >= 3:                    # add a road: a loop
        pairs = [[a, b] for a in range(n) for b in range(a + 1, n)
                 if [a, b] not in edges and [b, a] not in edges]
        if pairs:
            edges.append(rng.choice(pairs))
    elif kind in (3, 4) and edges and n >= 3:     # swap a road: n - 1 roads, but a loop and a lost group
        pairs = [[a, b] for a in range(n) for b in range(a + 1, n)
                 if [a, b] not in edges and [b, a] not in edges]
        if pairs:
            edges[rng.randrange(len(edges))] = rng.choice(pairs)
    elif kind == 5 and n >= 2:                    # any random edge set
        pairs = [[a, b] for a in range(n) for b in range(a + 1, n)]
        edges = rng.sample(pairs, rng.randint(0, len(pairs)))
    return n, edges


def test_random_against_definition():
    rng = random.Random(261)
    yes = 0
    for _ in range(4000):
        n, edges = random_case(rng)
        yes += all_agree(n, edges)
    assert 0.25 < yes / 4000 < 0.75, yes            # a real mix of true and false


def test_big_chain_and_star():
    n = 2000
    chain = [[i, i + 1] for i in range(n - 1)]
    star = [[0, i] for i in range(1, n)]
    for edges in (chain, star, chain[::-1]):
        for f in RUNGS:
            assert f(n, edges) is True
    bad = chain[:-1] + [[0, n - 2]]               # n - 1 roads, one closes a loop and one town is lost
    for f in RUNGS:
        assert f(n, bad) is False


def test_cost_numbers():
    n = 2000
    chain = [[i, i + 1] for i in range(n - 1)]
    assert search_steps(n, chain) == 1_999_000
    assert find_steps(n, chain) == 1998

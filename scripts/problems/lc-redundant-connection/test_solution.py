import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (CABLES, LOOP_CABLES, N, OFFICIAL, WRONG, find_steps, join_the_computers_wrong,  # noqa: E402
                      redundant_connection, remove_and_check, removal_steps, removal_trace, search_first,
                      search_steps, search_trace, trim_dead_ends, trim_rounds, union_trace, worst_for_removal,
                      worst_for_search)

RUNGS = [remove_and_check, search_first, redundant_connection, trim_dead_ends]


def all_agree(edges):
    got = [f([list(e) for e in edges]) for f in RUNGS]
    for f, g in zip(RUNGS, got):
        assert g == got[0], (f.__name__, edges, got)
    return got[0]


def test_official_examples():
    for edges, want in OFFICIAL:
        assert all_agree(edges) == want


def test_edge_cases():
    assert all_agree([[1, 2], [1, 3], [2, 3]]) == [2, 3]          # the smallest input, n = 3
    assert all_agree([[2, 3], [1, 3], [1, 2]]) == [1, 2]          # same triangle, other order
    assert all_agree([[1, 2], [2, 3], [3, 4], [4, 5], [1, 5]]) == [1, 5]   # the whole network is one loop
    assert all_agree([[1, 2], [1, 3], [2, 3], [3, 4], [4, 5]]) == [2, 3]   # the answer is early in the list
    assert all_agree([[1, 4], [3, 4], [1, 3], [1, 2], [1, 5]]) == [1, 3]


def test_card_examples():
    assert len(CABLES) == N == 7
    assert all_agree(CABLES) == [2, 5]
    on_loop = [e for e in CABLES if e in LOOP_CABLES]
    assert on_loop == LOOP_CABLES and LOOP_CABLES[-1] == [2, 5]
    # every loop cable can be removed; no other cable can
    for i, e in enumerate(CABLES):
        rest = CABLES[:i] + CABLES[i + 1:]
        reach, stack = {1}, [1]
        while stack:
            c = stack.pop()
            for a, b in rest:
                for x, y in ((a, b), (b, a)):
                    if x == c and y not in reach:
                        reach.add(y)
                        stack.append(y)
        assert (len(reach) == N) == (e in LOOP_CABLES)


def test_removal_trace():
    assert removal_trace(CABLES) == [(6, [7]), (5, [6]), (4, [])]


def test_search_trace():
    s = search_trace(CABLES)
    assert [(a, b) for a, b, *_ in s] == [(1, 2), (4, 5), (2, 3), (3, 4), (2, 5)]
    assert [o for _, _, o, _ in s] == [[1], [4], [2, 1], [3, 2, 1], [2, 1, 3, 4, 5]]
    assert [r for *_, r in s] == [None, None, None, None, [2, 3, 4, 5]]


def test_union_trace():
    t = union_trace(CABLES)
    assert len(t) == 5 and [e["same"] for e in t] == [False, False, False, False, True]
    assert [e["parent"][1:] for e in t] == [[1, 1, 3, 4, 5, 6, 7], [1, 1, 3, 4, 4, 6, 7], [1, 1, 1, 4, 4, 6, 7],
                                            [1, 1, 1, 1, 4, 6, 7], [1, 1, 1, 1, 1, 6, 7]]
    assert t[4]["climb_a"] == [2, 1] and t[4]["climb_b"] == [5, 4, 1]
    assert t[4]["halved"] == [(5, 4, 1)]
    assert t[4]["ra"] == t[4]["rb"] == 1


def test_trim_rounds():
    assert trim_rounds(CABLES) == ([[6, 7], [1]], [2, 3, 4, 5])


def test_the_mistake():
    assert all_agree(WRONG) == [1, 2]
    assert join_the_computers_wrong(WRONG) is None


def random_case(rng):
    """A random labelled tree plus one new cable, shuffled. Also returns the true answer, built from the loop:
    the extra cable and the tree's path between its ends; the one listed last wins."""
    n = rng.randint(3, 12)
    labels = list(range(1, n + 1))
    rng.shuffle(labels)
    up = {labels[0]: None}
    tree = []
    for i in range(1, n):
        p = labels[rng.randrange(i)]
        up[labels[i]] = p
        tree.append(sorted((p, labels[i])))
    pairs = [[a, b] for a in range(1, n + 1) for b in range(a + 1, n + 1) if [a, b] not in tree]
    extra = rng.choice(pairs)

    def chain(c):
        out = [c]
        while up[out[-1]] is not None:
            out.append(up[out[-1]])
        return out

    ca, cb = chain(extra[0]), chain(extra[1])
    meet = next(c for c in ca if c in cb)
    path = ca[:ca.index(meet) + 1] + cb[:cb.index(meet)][::-1]
    loop = [sorted(p) for p in zip(path, path[1:])] + [extra]
    edges = tree + [extra]
    rng.shuffle(edges)
    return edges, edges[max(edges.index(e) for e in loop)]


def test_random_against_the_loop():
    rng = random.Random(684)
    last = 0
    for _ in range(5000):
        edges, want = random_case(rng)
        assert all(a < b for a, b in edges)
        assert all_agree(edges) == want, edges
        last += want == edges[-1]
    assert 500 < last < 4500, last        # the answer is often not the final cable


def test_cost_numbers():
    n = 1000
    assert len(worst_for_removal(n)) == len(worst_for_search(n)) == n
    assert all_agree(worst_for_removal(n)) == [1, 3]
    assert removal_steps(worst_for_removal(n)) == 1_497_499
    assert search_steps(worst_for_search(n)) == 500_500
    for edges in (worst_for_removal(n), worst_for_search(n)):
        calls, follows = find_steps(edges)
        assert calls <= 2000 and follows <= 2000, (calls, follows)
    assert find_steps(worst_for_search(n)) == (2000, 999)        # the bar on the cost card: 2,999 steps
    tries = removal_trace(worst_for_removal(n))
    assert len(tries) == 998 and not tries[-1][1]

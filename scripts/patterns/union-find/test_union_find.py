import random
import sys

from union_find import (find, union, count_networks, extra_cable, find_plain, union_careless,
                        N, CABLES, EXTRA_N, EXTRA_CABLES, CHAIN_N, CHAIN_UNIONS,
                        path_to_root, union_trace, compress_trace, careless_chain, by_size_star)


def brute_count(n, cables):
    """Search again from scratch: label every computer by a graph search."""
    adj = [[] for _ in range(n)]
    for a, b in cables:
        adj[a].append(b)
        adj[b].append(a)
    seen, groups = [False] * n, 0
    for s in range(n):
        if not seen[s]:
            groups += 1
            seen[s] = True
            stack = [s]
            while stack:
                v = stack.pop()
                for w in adj[v]:
                    if not seen[w]:
                        seen[w] = True
                        stack.append(w)
    return groups


def brute_same(n, cables, a, b):
    adj = [[] for _ in range(n)]
    for x, y in cables:
        adj[x].append(y)
        adj[y].append(x)
    seen, stack = {a}, [a]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return b in seen


def brute_extra(n, cables):
    """The first cable whose ends were already connected by the earlier cables."""
    for k, (a, b) in enumerate(cables):
        if brute_same(n, cables[:k], a, b):
            return a, b
    return None


# ---------- the card examples ----------
def test_count_example():
    assert count_networks(N, CABLES) == [7, 6, 5, 4, 3, 3, 2]


def test_trace_example():
    ev = union_trace(N, CABLES)
    assert [e["groups"] for e in ev] == [7, 6, 5, 4, 3, 3, 2]
    assert [e["joined"] for e in ev] == [True] * 5 + [False, True]
    # on a tie the root of a stays the root
    assert ev[0]["after"] == [0, 0, 2, 3, 4, 5, 6, 7]
    assert ev[3]["after"] == [0, 0, 2, 2, 4, 4, 6, 6]
    # one and three: find climbs 1 -> 0 and 3 -> 2, then 2 hangs under 0
    assert ev[4]["path_a"] == [1, 0] and ev[4]["path_b"] == [3, 2]
    assert ev[4]["after"] == [0, 0, 0, 2, 4, 4, 6, 6]
    # two and one already share root zero; nothing changes (no path longer than one step)
    assert ev[5]["path_a"] == [2, 0] and ev[5]["path_b"] == [1, 0] and ev[5]["after"] == ev[5]["before"]
    assert ev[6]["after"] == [0, 0, 0, 2, 4, 4, 4, 6]
    assert ev[6]["size"][0] == 4 and ev[6]["size"][4] == 4


def test_extra_example():
    assert extra_cable(EXTRA_N, EXTRA_CABLES) == (2, 3)
    ev = union_trace(EXTRA_N, EXTRA_CABLES)
    assert [e["after"] for e in ev] == [[0, 0, 2, 3, 4], [0, 0, 0, 3, 4], [0, 0, 0, 0, 4],
                                        [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
    assert ev[-1]["path_a"] == [2, 0] and ev[-1]["path_b"] == [3, 0] and not ev[-1]["joined"]


def test_chain_and_star():
    chain = careless_chain()
    assert chain == [1, 2, 3, 4, 4]
    assert path_to_root(chain, 0) == [0, 1, 2, 3, 4]
    assert by_size_star() == [0, 0, 0, 0, 0]
    path, moves = compress_trace(chain, 0)
    assert path == [0, 1, 2, 3, 4]
    assert moves == [(0, 1, 4), (1, 2, 4), (2, 3, 4)]
    assert chain == [4, 4, 4, 4, 4]


# ---------- edges ----------
def test_edges():
    assert count_networks(0, []) == []
    assert count_networks(1, [(0, 0)]) == [1]
    assert count_networks(3, []) == []
    assert extra_cable(3, [(0, 1), (1, 2)]) is None
    assert extra_cable(2, [(0, 1), (1, 0)]) == (1, 0)
    assert extra_cable(1, [(0, 0)]) == (0, 0)
    p, s = [0, 1], [1, 1]
    assert union(p, s, 0, 1) and not union(p, s, 1, 0) and p == [0, 0] and s[0] == 2


def test_long_chain_no_recursion_limit():
    n = sys.getrecursionlimit() * 3
    parent = list(range(n))
    for i in range(n - 1):
        union_careless(parent, i, i + 1)
    assert find_plain(parent, 0) == n - 1
    assert find(parent, 0) == n - 1
    assert all(parent[v] == n - 1 for v in range(n))


# ---------- random against brute force ----------
def test_random_counts():
    rng = random.Random(23)
    for _ in range(1500):
        n = rng.randint(1, 12)
        cables = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 16))]
        got = count_networks(n, cables)
        assert got == [brute_count(n, cables[:k + 1]) for k in range(len(cables))]


def test_random_extra():
    rng = random.Random(24)
    for _ in range(1500):
        n = rng.randint(1, 12)
        cables = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 16))]
        assert extra_cable(n, cables) == brute_extra(n, cables)


def test_random_tree_plus_one():
    """The redundant-connection shape: a tree plus one cable. Removing the answer leaves a tree."""
    rng = random.Random(25)
    for _ in range(1500):
        n = rng.randint(3, 14)
        tree = [(v, rng.randrange(v)) for v in range(1, n)]
        a, b = rng.sample(range(n), 2)
        while (a, b) in tree or (b, a) in tree:
            a, b = rng.sample(range(n), 2)
        cables = tree + [(a, b)]
        rng.shuffle(cables)
        got = extra_cable(n, cables)
        assert got is not None
        rest = list(cables)
        rest.remove(got)
        assert brute_count(n, rest) == 1 and len(rest) == n - 1


def test_random_invariants():
    """Roots name groups, sizes add up, and trees stay at most log2(n) deep."""
    rng = random.Random(26)
    for _ in range(1500):
        n = rng.randint(1, 40)
        parent, size = list(range(n)), [1] * n
        cables = []
        for _ in range(rng.randint(0, 50)):
            a, b = rng.randrange(n), rng.randrange(n)
            joined = union(parent, size, a, b)
            assert joined == (not brute_same(n, cables, a, b))
            cables.append((a, b))
            if rng.random() < 0.3:
                x = rng.randrange(n)
                before = parent[:]
                r = find(parent, x)
                assert r == find_plain(before, x)
                assert all(parent[v] == r for v in path_to_root(before, x)[:-1])
        roots = {find_plain(parent, v) for v in range(n)}
        assert len(roots) == brute_count(n, cables)
        assert sum(size[r] for r in roots) == n
        for v in range(n):
            assert (len(path_to_root(parent, v)) - 1) <= max(n, 1).bit_length() - 1
        for u in range(n):
            for v in range(n):
                assert (find_plain(parent, u) == find_plain(parent, v)) == brute_same(n, cables, u, v)


def test_careless_random():
    rng = random.Random(27)
    for _ in range(1000):
        n = rng.randint(1, 12)
        parent = list(range(n))
        cables = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 14))]
        for a, b in cables:
            union_careless(parent, a, b)
        assert len({find_plain(parent, v) for v in range(n)}) == brute_count(n, cables)


def test_pointer_steps():
    """The cost card: 100,000 random cables on 100,000 computers take about 268,000 pointer steps."""
    n = 100_000
    rng = random.Random(1)
    parent, size = list(range(n)), [1] * n
    steps = 0

    def counted_find(x):
        nonlocal steps
        root = x
        while parent[root] != root:
            root = parent[root]
            steps += 1
        while x != root:
            nxt = parent[x]
            parent[x] = root
            x = nxt
            steps += 1
        return root

    for _ in range(n):
        a, b = rng.randrange(n), rng.randrange(n)
        ra, rb = counted_find(a), counted_find(b)
        if ra != rb:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
    assert 260_000 <= steps <= 275_000 and steps < 3 * n
    # the same cables through the real functions give the same groups
    rng = random.Random(1)
    p2, s2 = list(range(n)), [1] * n
    for _ in range(n):
        union(p2, s2, rng.randrange(n), rng.randrange(n))
    assert {find(p2, v) for v in range(n)} == {find(parent, v) for v in range(n)}

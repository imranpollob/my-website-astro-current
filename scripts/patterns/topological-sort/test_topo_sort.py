import itertools, math, random
from graphlib import TopologicalSorter, CycleError
from topo_sort import (count_needs, topo_order, can_finish, count_rounds, kahn_trace, round_trace,
                       COURSES, ARROWS, CYCLE_NODES, CYCLE_ARROWS)


def valid(order, nodes, edges):
    pos = {v: i for i, v in enumerate(order)}
    return sorted(order) == sorted(nodes) and all(pos[a] < pos[b] for a, b in edges)


def brute_exists(nodes, edges):
    return any(valid(list(p), nodes, edges) for p in itertools.permutations(nodes))


def graphlib_ok(nodes, edges):
    ts = TopologicalSorter()
    for v in nodes:
        ts.add(v)
    for a, b in edges:
        ts.add(b, a)
    try:
        ts.prepare()
        return True
    except CycleError:
        return False


def longest_chain(nodes, edges):
    after = {v: [b for a, b in edges if a == v] for v in nodes}
    memo = {}
    def depth(v):
        if v not in memo:
            memo[v] = 1 + max((depth(w) for w in after[v]), default=0)
        return memo[v]
    return max((depth(v) for v in nodes), default=0)


def rand_graph(rng, n, dag):
    nodes = list(range(n))
    rng.shuffle(nodes)
    rank = {v: i for i, v in enumerate(rng.sample(nodes, n))}
    edges = set()
    for _ in range(rng.randint(0, n * 2)):
        a, b = rng.choice(nodes), rng.choice(nodes)
        if a == b:
            continue
        if dag and rank[a] > rank[b]:
            a, b = b, a
        edges.add((a, b))
    edges = list(edges)
    rng.shuffle(edges)
    return nodes, edges


def test_example():
    order = topo_order(COURSES, ARROWS)
    assert order == ["Code", "Math", "Web", "Data", "Graphs", "Project"]
    assert valid(order, COURSES, ARROWS)
    assert can_finish(COURSES, ARROWS)
    after, need = count_needs(COURSES, ARROWS)
    assert need == {"Code": 0, "Data": 2, "Graphs": 2, "Math": 0, "Project": 2, "Web": 1}


def test_alphabetical_fails():
    # the shortcut on the obvious-way card: alphabetical order puts Data before Math
    assert not valid(COURSES, COURSES, ARROWS)
    pos = {v: i for i, v in enumerate(COURSES)}
    broken = [(a, b) for a, b in ARROWS if pos[a] > pos[b]]
    assert broken == [("Math", "Data"), ("Math", "Graphs"), ("Web", "Project")]


def test_order_counts():
    assert math.factorial(6) == 720
    assert math.factorial(15) == 1_307_674_368_000
    assert sum(1 for p in itertools.permutations(COURSES) if valid(list(p), COURSES, ARROWS)) > 1


def test_cycle_example():
    order = topo_order(CYCLE_NODES, CYCLE_ARROWS)
    assert order == ["Code"]
    assert not can_finish(CYCLE_NODES, CYCLE_ARROWS)
    assert count_rounds(CYCLE_NODES, CYCLE_ARROWS) is None
    assert not graphlib_ok(CYCLE_NODES, CYCLE_ARROWS)


def test_edges():
    assert topo_order([], []) == []
    assert can_finish([], [])
    assert count_rounds([], []) == 0
    assert topo_order(["a"], []) == ["a"]
    assert topo_order(["a", "b"], [("a", "b"), ("b", "a")]) == []
    assert count_rounds(["a", "b", "c"], []) == 1


def test_random_against_brute():
    rng = random.Random(7)
    for k in range(3000):
        n = rng.randint(0, 7)
        nodes, edges = rand_graph(rng, n, dag=k % 2 == 0)
        order = topo_order(nodes, edges)
        exists = brute_exists(nodes, edges)
        assert exists == graphlib_ok(nodes, edges)
        assert can_finish(nodes, edges) == exists
        if exists:
            assert valid(order, nodes, edges)
            assert count_rounds(nodes, edges) == longest_chain(nodes, edges)
            # every round is a set of courses with nothing between them
            rounds = round_trace(nodes, edges)
            flat = [v for r in rounds for v in r]
            assert valid(flat, nodes, edges)
        else:
            assert len(order) < n
            assert count_rounds(nodes, edges) is None


def test_bigger_dags():
    rng = random.Random(11)
    for _ in range(300):
        n = rng.randint(8, 60)
        nodes, edges = rand_graph(rng, n, dag=True)
        order = topo_order(nodes, edges)
        assert valid(order, nodes, edges)
        assert graphlib_ok(nodes, edges)
        assert count_rounds(nodes, edges) == longest_chain(nodes, edges)


def test_walk_trace():
    ev = kahn_trace(COURSES, ARROWS)
    assert ev[0] == ("start", {"Code": 0, "Data": 2, "Graphs": 2, "Math": 0, "Project": 2, "Web": 1}, ["Code", "Math"])
    assert ev[1:] == [
        ("take", "Code", [("Data", 1, False), ("Web", 0, True)], ["Math", "Web"]),
        ("take", "Math", [("Data", 0, True), ("Graphs", 1, False)], ["Web", "Data"]),
        ("take", "Web", [("Project", 1, False)], ["Data"]),
        ("take", "Data", [("Graphs", 0, True)], ["Graphs"]),
        ("take", "Graphs", [("Project", 0, True)], ["Project"]),
        ("take", "Project", [], []),
    ]
    assert [e[1] for e in ev[1:]] == topo_order(COURSES, ARROWS)
    # 6 takes and 7 count drops: each course once, each arrow once
    assert len(ev) - 1 == 6 and sum(len(e[2]) for e in ev[1:]) == 7


def test_cycle_trace():
    ev = kahn_trace(CYCLE_NODES, CYCLE_ARROWS)
    assert ev == [("start", {"Code": 0, "Data": 2, "Graphs": 1, "Web": 1}, ["Code"]),
                  ("take", "Code", [("Data", 1, False)], [])]


def test_round_trace():
    assert round_trace(COURSES, ARROWS) == [["Code", "Math"], ["Web", "Data"], ["Graphs"], ["Project"]]
    assert count_rounds(COURSES, ARROWS) == 4 == longest_chain(COURSES, ARROWS)

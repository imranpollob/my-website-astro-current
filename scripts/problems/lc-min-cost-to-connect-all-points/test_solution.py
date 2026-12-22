import os
import random
import sys
from itertools import combinations

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solution  # noqa: E402
from solution import (OFFICIAL, POINTS, connects_all, dist, groups, measure_again, measured_again,  # noqa: E402
                      measured_once, min_cost_connect_points, mistake_links, nearest_links, number_of_networks,
                      number_of_sets, overwrite_the_number, rescan_trace, sorted_links, sorted_trace,
                      table_trace, try_every_set)

FAST = [measure_again, min_cost_connect_points, sorted_links]
P, Q, R, S, T, U = range(6)


def all_agree(points, brute=True):
    rungs = ([try_every_set] if brute else []) + FAST
    got = [f([list(p) for p in points]) for f in rungs]
    for f, value in zip(rungs, got):
        assert value == got[0], (f.__name__, points, got)
    return got[0]


def random_points(n, lim):
    cells = set()
    while len(cells) < n:
        cells.add((random.randint(-lim, lim), random.randint(-lim, lim)))
    return [list(c) for c in cells]


def test_official_examples():
    for points, want in OFFICIAL:
        assert all_agree(points) == want


def test_edge_cases():
    assert all_agree([[7, -3]]) == 0                                  # one point, no links
    assert all_agree([[0, 0], [-4, 5]]) == 9                          # two points
    assert all_agree([[0, 0], [0, 3], [0, 9], [0, 4]]) == 9           # all on one line
    assert all_agree([[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) == 8  # many equal costs
    big = 10 ** 6
    assert all_agree([[-big, -big], [big, big]]) == 4 * big           # the largest coordinates


def test_random_against_brute_force():
    random.seed(1584)
    for _ in range(1500):
        all_agree(random_points(random.randint(1, 6), random.choice([2, 5, 50])))
    for _ in range(12):
        all_agree(random_points(7, 6))


def test_random_larger_inputs():
    random.seed(2)
    for _ in range(300):
        all_agree(random_points(random.randint(8, 40), random.choice([5, 100, 10 ** 6])), brute=False)


def test_largest_input():
    random.seed(3)
    pts = random_points(1000, 10 ** 6)
    assert min_cost_connect_points(pts) == sorted_links(pts)


def test_card_example():
    assert all_agree(POINTS) == 18
    # exactly one cheapest network, so every card draws the same one
    n = len(POINTS)
    nets = [(sum(dist(POINTS[i], POINTS[j]) for i, j in ls), ls)
            for ls in combinations(combinations(range(n), 2), n - 1) if connects_all(n, ls)]
    assert len(nets) == number_of_networks(6) == 1296
    assert [ls for c, ls in nets if c == 18] == [((P, R), (Q, R), (R, S), (S, T), (T, U))]
    assert number_of_sets(6) == 3003
    assert dist(POINTS[R], POINTS[T]) == 8 and abs(POINTS[T][0] - POINTS[R][0]) == 6


def test_the_sets_shown_on_the_obvious_cards():
    loop = [(P, Q), (Q, R), (P, R), (R, S), (S, T)]
    other = [(P, Q), (Q, R), (R, S), (S, T), (T, U)]
    cost = lambda ls: sum(dist(POINTS[i], POINTS[j]) for i, j in ls)
    assert not connects_all(6, loop) and groups(6, loop) == [[P, Q, R, S, T], [U]]
    assert connects_all(6, other) and cost(other) == 19
    chain = [(P, R), (Q, R), (Q, T), (S, T), (S, U)]
    assert connects_all(6, chain) and cost(chain) == 23


def test_nearest_links():
    links = nearest_links(POINTS)
    assert links == [(P, R), (Q, R), (S, T), (T, U)]
    assert groups(6, links) == [[P, Q, R], [S, T, U]]
    across = {(i, j): dist(POINTS[i], POINTS[j]) for i in (P, Q, R) for j in (S, T, U)}
    assert min(across, key=across.get) == (R, S) and across[(R, S)] == 5
    assert sorted(across.values())[1] > 5


def test_exchange_argument_card():
    used = [(P, R), (Q, R), (Q, T), (S, T), (T, U)]
    cost = lambda ls: sum(dist(POINTS[i], POINTS[j]) for i, j in ls)
    assert connects_all(6, used) and cost(used) == 20
    assert dist(POINTS[Q], POINTS[T]) == 7
    swapped = [e for e in used if e != (Q, T)] + [(R, S)]
    assert connects_all(6, swapped) and cost(swapped) == 18


def test_rescan_trace():
    rounds = rescan_trace(POINTS)
    assert [len(links) for links, _ in rounds] == [5, 8, 9, 8, 5]
    assert [w for _, w in rounds] == [(4, P, R), (3, R, Q), (5, R, S), (3, S, T), (3, T, U)]
    assert sum((P, S) in links for links, _ in rounds) == 3
    assert sum(len(links) for links, _ in rounds) == measured_again(6) == 35


def test_table_trace():
    steps = table_trace(POINTS)
    assert [(p, c, v) for p, c, v, _ in steps] == [(P, 0, None), (R, 4, P), (Q, 3, R), (S, 5, R), (T, 3, S), (U, 3, T)]
    assert [{q: c for q, (c, _) in t.items()} for *_, t in steps] == [
        {Q: 5, R: 4, S: 9, T: 12, U: 15}, {Q: 3, S: 5, T: 8, U: 11}, {S: 5, T: 7, U: 10}, {T: 3, U: 6}, {U: 3}, {}]


def test_sorted_trace():
    assert sorted_trace(POINTS) == [(3, Q, R, True), (3, S, T, True), (3, T, U, True), (4, P, R, True),
                                    (5, P, Q, False), (5, R, S, True)]


def test_the_mistake():
    assert overwrite_the_number(POINTS) == 23
    links = mistake_links(POINTS)
    assert links == [(P, R), (R, Q), (Q, T), (T, S), (S, U)]           # one chain, P to U
    assert sum(dist(POINTS[a], POINTS[b]) for a, b in links) == 23
    assert min_cost_connect_points(POINTS) == 18


def test_counted_distances():
    # count the real calls made by the two growing rungs
    real, calls = solution.dist, []
    solution.dist = lambda a, b: calls.append(1) or real(a, b)
    try:
        for n in (2, 6, 25):
            pts = random_points(n, 1000)
            calls.clear()
            measure_again(pts)
            assert len(calls) == measured_again(n) == n * (n * n - 1) // 6
    finally:
        solution.dist = real
    assert measured_again(1000) == 166_666_500
    assert measured_once(1000) == 499_500
    assert len(str(number_of_networks(1000))) == 2995
    assert number_of_networks(10) == 100_000_000


class CountingPoints(list):
    reads = 0

    def __getitem__(self, i):
        self.reads += 1
        return super().__getitem__(i)


def test_the_answer_measures_each_pair_once():
    # min_cost_connect_points reads points[p] once per pick, and points[q] once per distance
    for n in (1, 2, 6, 25, 1000):
        pts = CountingPoints(random_points(n, 10 ** 6))
        min_cost_connect_points(pts)
        assert pts.reads - n == measured_once(n)

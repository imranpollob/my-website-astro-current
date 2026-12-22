import random

from solution import (brute_trace, heap_trace, min_interval, min_interval_brute, min_interval_buggy_if,
                      min_interval_open_list, min_interval_smallest_first, open_list_trace, smallest_first_trace)

RUNGS = [min_interval_brute, min_interval_open_list, min_interval, min_interval_smallest_first]

# our example, in the order it arrives
IV = [[8, 13], [2, 9], [6, 7], [4, 7]]
QS = [10, 6, 3, 15]


def oracle(intervals, queries):
    # straight from the statement: the size is the number of whole numbers the interval holds
    sets = [set(range(s, e + 1)) for s, e in intervals]
    return [min((len(x) for x in sets if q in x), default=-1) for q in queries]


def check(intervals, queries, want):
    assert oracle(intervals, queries) == want
    for f in RUNGS:
        iv, qs = [list(x) for x in intervals], list(queries)
        assert f(iv, qs) == want, (f.__name__, intervals, queries)
        assert iv == [list(x) for x in intervals] and qs == list(queries), f.__name__   # inputs untouched


def test_official_examples():
    check([[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5], [3, 3, 1, 4])
    check([[2, 3], [2, 5], [1, 8], [20, 25]], [2, 19, 5, 22], [2, -1, 4, 6])


def test_our_example():
    check(IV, QS, [6, 2, 8, -1])


def test_edge_cases():
    check([[4, 4]], [4, 3, 5], [1, -1, -1])                      # a single point
    check([[3, 7]], [3, 7, 2, 8], [5, 5, -1, -1])                # both ends count
    check([[2, 6], [2, 6]], [2, 6, 4], [5, 5, 5])                # identical intervals
    check([[1, 9], [2, 8], [3, 7]], [5, 2, 9, 1], [5, 7, 9, 9])  # nested
    check(IV, [6, 6, 10, 6], [2, 2, 6, 2])                       # repeated queries
    check([[5, 6]], [1, 9], [-1, -1])                            # nothing contains either
    for f in RUNGS:                                              # the largest values, without building sets
        assert f([[1, 10**7], [10**7, 10**7]], [1, 10**7]) == [10**7, 1]


def test_random():
    rng = random.Random(1851)
    for _ in range(4000):
        hi = rng.choice([4, 8, 15, 30])
        iv = []
        for _ in range(rng.randint(1, 9)):
            s = rng.randint(1, hi)
            iv.append([s, rng.randint(s, hi)])
        qs = [rng.randint(1, hi + 2) for _ in range(rng.randint(1, 9))]
        check(iv, qs, oracle(iv, qs))


def test_brute_trace():
    t = brute_trace(IV, QS)
    assert t == [(10, ["in", "ended", "ended", "ended"], 6),
                 (6, ["early", "in", "in", "in"], 2),
                 (3, ["early", "in", "early", "early"], 8),
                 (15, ["ended"] * 4, -1)]
    # the cost card: 5 of the 16 checks land on an interval that contains the query
    assert sum(s.count("in") for _, s, _ in t) == 5


def test_open_list_trace():
    assert open_list_trace(IV, QS) == [
        (3, [(2, 9)], [(2, 9)], [], [(2, 9)], 8),
        (6, [(4, 7), (6, 7)], [(2, 9), (4, 7), (6, 7)], [], [(2, 9), (4, 7), (6, 7)], 2),
        (10, [(8, 13)], [(2, 9), (4, 7), (6, 7), (8, 13)], [(2, 9), (4, 7), (6, 7)], [(8, 13)], 6),
        (15, [], [(8, 13)], [(8, 13)], [], -1)]


def test_open_list_worst_case():
    # the crowded card: six intervals that cover all six queries give 36 looks
    iv = [[1 + k, 13 + k] for k in range(6)]
    qs = [7, 8, 9, 10, 11, 12]
    assert sum(len(step[2]) for step in open_list_trace(iv, qs)) == 36


def test_heap_trace():
    assert heap_trace(IV, QS) == [
        (3, [(8, 9)], [], [(8, 9)], 8),
        (6, [(4, 7), (2, 7)], [], [(2, 7), (4, 7), (8, 9)], 2),
        (10, [(6, 13)], [(2, 7), (4, 7)], [(6, 13), (8, 9)], 6),       # (8, 9) has ended, but is buried
        (15, [], [(6, 13), (8, 9)], [], -1)]


def test_each_interval_pushed_once_popped_at_most_once():
    rng = random.Random(7)
    for _ in range(300):
        iv = [[s, s + rng.randint(0, 9)] for s in (rng.randint(1, 20) for _ in range(rng.randint(1, 12)))]
        t = heap_trace(iv, [rng.randint(1, 30) for _ in range(10)])
        assert sum(len(x[2]) for x in t) <= sum(len(x[1]) for x in t) <= len(iv)


def test_small_heap_cards():
    # "smallest on top": query 9 pops size 3 (ends 7), then reads size 5 (ends 12)
    assert heap_trace([[5, 7], [8, 12], [6, 14]], [9]) == [(9, [(3, 7), (9, 14), (5, 12)], [(3, 7)], [(5, 12), (9, 14)], 5)]
    # "can wait in the heap": query 11 reads size 3 while size 7 (ends 9) is buried and ended
    assert heap_trace([[3, 9], [10, 12]], [11]) == [(11, [(7, 9), (3, 12)], [], [(3, 12), (7, 9)], 3)]


def test_smallest_first_trace():
    assert smallest_first_trace(IV, QS) == [((6, 7), 2, [6]), ((4, 7), 4, []), ((8, 13), 6, [10]), ((2, 9), 8, [3])]


def test_watch_out():
    # popping only once at query 10 leaves size 4 (ended at 7) on top
    assert min_interval_buggy_if(IV, [3, 6, 10]) == [8, 2, 4]
    assert min_interval(IV, [3, 6, 10]) == [8, 2, 6]

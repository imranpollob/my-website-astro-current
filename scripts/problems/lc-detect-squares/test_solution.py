import random
from collections import Counter
from math import comb

import pytest

from solution import (DetectSquares, ListSquares, NoSizeCheck, TripleSquares, run, trace_far,
                      trace_triples, worst_total)

CLASSES = [TripleSquares, ListSquares, DetectSquares]

# The example on the cards. STREAM[:8] is the first question, the ninth add is a second (5, 1).
STREAM = [(2, 6), (5, 6), (7, 1), (2, 3), (3, 1), (7, 3), (8, 5), (5, 1), (5, 1)]
ASK = (5, 3)


def brute(points, query):
    """Independent of every rung: walk all sides and all four directions, multiply copies."""
    have = Counter(points)
    qx, qy = query
    reach = max((abs(x - qx) for x, _ in have), default=0)
    return sum(have[qx + dx * s, qy] * have[qx, qy + dy * s] * have[qx + dx * s, qy + dy * s]
               for s in range(1, reach + 1) for dx in (-1, 1) for dy in (-1, 1))


def ask(cls, points, query):
    return run(cls, [("add", p) for p in points] + [("count", query)])[0]


@pytest.mark.parametrize("cls", CLASSES)
def test_official_example(cls):
    ops = [("add", [3, 10]), ("add", [11, 2]), ("add", [3, 2]), ("count", [11, 10]),
           ("count", [14, 8]), ("add", [11, 2]), ("count", [11, 10])]
    assert run(cls, ops) == [1, 0, 2]


@pytest.mark.parametrize("cls", CLASSES)
def test_card_example(cls):
    assert ask(cls, STREAM[:8], ASK) == 2                       # "The answer is two."
    assert ask(cls, STREAM, ASK) == 3                           # second copy of (5, 1)
    assert ask(cls, STREAM + [(2, 3)], ASK) == 4                # "Add one point, and ask again"
    assert ask(cls, STREAM + [ASK, ASK], ASK) == 3              # the query point stored: no squares


@pytest.mark.parametrize("cls", CLASSES)
def test_edge_cases(cls):
    assert ask(cls, [], (0, 0)) == 0
    assert ask(cls, [(4, 4)] * 6, (4, 4)) == 0                  # zero area
    assert ask(cls, [(0, 2), (3, 2), (3, 0)], (0, 0)) == 0      # a rectangle, not a square
    assert ask(cls, [(1, 0), (2, 1), (1, 2)], (0, 1)) == 0      # a tilted square does not count
    # copies on each of the three corners multiply
    assert ask(cls, [(2, 0)] * 2 + [(0, 2)] * 3 + [(2, 2)] * 4, (0, 0)) == 24
    # one square on each of the four sides of the query
    around = [(5 + dx * 2, 5) for dx in (-1, 1)] + [(5, 5 + dy * 2) for dy in (-1, 1)]
    around += [(5 + dx * 2, 5 + dy * 2) for dx in (-1, 1) for dy in (-1, 1)]
    assert ask(cls, around, (5, 5)) == 4
    # corners at the limits, and a mirror corner that would be negative
    assert ask(cls, [(0, 1000), (1000, 1000), (1000, 0)], (0, 0)) == 1
    assert ask(cls, [(1, 0), (0, 1), (1, 1)], (0, 0)) == 1


def test_no_size_check_is_the_bug_on_the_card():
    assert ask(NoSizeCheck, STREAM, ASK) == 3
    assert ask(NoSizeCheck, STREAM + [ASK, ASK], ASK) == 3 + 2 * 2 * 2 == 11


def test_counting_never_changes_the_tally():
    store = DetectSquares()
    for p in STREAM:
        store.add(p)
    before = dict(store.at)
    store.count(ASK)
    store.count((0, 0))
    assert dict(store.at) == before and len(before) == 8 and before[5, 1] == 2


def test_walk_traces():
    tries = trace_triples(STREAM, ASK)
    assert len(tries) == comb(9, 3) == 84
    hits = [(k, trio) for k, trio, hit, _ in tries if hit]
    assert [t for _, t in hits] == [(0, 1, 3), (2, 5, 7), (2, 5, 8)]
    assert [k for k, _ in hits] == [2, 60, 61]
    far = trace_far(STREAM, ASK)
    assert [(p, kind, up, across, gain, total) for p, kind, up, across, gain, total in far] == [
        ((2, 6), "corner", 1, 1, 1, 1), ((5, 6), "level", 0, 0, 0, 1), ((7, 1), "corner", 2, 1, 2, 3),
        ((2, 3), "level", 0, 0, 0, 3), ((3, 1), "corner", 2, 0, 0, 3), ((7, 3), "level", 0, 0, 0, 3),
        ((8, 5), "rect", 0, 0, 0, 3), ((5, 1), "level", 0, 0, 0, 3), ((5, 1), "level", 0, 0, 0, 3)]


def test_cost_card_numbers():
    triples, a = worst_total(lambda a: comb(a, 3))
    assert 10**12 < triples < 1.5 * 10**12 and 2200 < a < 2300
    listed, a = worst_total(lambda a: a * (2 * a + 1))           # one pass, two more per far corner
    assert round(listed / 10**9) == 8 and 1990 < a < 2010
    assert worst_total(lambda a: 3 * a) == (6_750_000, 1500)     # the visit and two lookups


def test_random_against_brute():
    rng = random.Random(2013)
    asked = nonzero = 0
    for _ in range(1500):
        side = rng.randint(1, 4)
        points, ops, want = [], [], []
        for _ in range(rng.randint(1, 30)):
            p = (rng.randint(0, side), rng.randint(0, side))
            if rng.random() < 0.7:
                points.append(p)
                ops.append(("add", p))
            else:
                ops.append(("count", p))
                want.append(brute(points, p))
        asked += len(want)
        nonzero += sum(w > 0 for w in want)
        for cls in CLASSES:
            assert run(cls, ops) == want, (cls.__name__, ops)
    assert asked > 5000 and nonzero > asked * 0.2, (asked, nonzero)

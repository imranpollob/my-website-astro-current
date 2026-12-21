import os
import random
import sys
from itertools import combinations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (  # noqa: E402
    pairs, three_sum, three_sum_brute, three_sum_hash, three_sum_no_skip, three_sum_skip_next, trace,
)

EX = [2, -2, 0, -4, 2, 0, -2]  # the short's example, as given
SORTED = [-4, -2, -2, 0, 0, 2, 2]
RUNGS = [three_sum_brute, three_sum_hash, three_sum]


def norm(r):
    """The answer as a sorted list of triples; order of triples does not matter."""
    return sorted(sorted(t) for t in r)


def test_official_examples():
    for f in RUNGS:
        assert norm(f([-1, 0, 1, 2, -1, -4])) == [[-1, -1, 2], [-1, 0, 1]]
        assert f([0, 1, 1]) == []
        assert f([0, 0, 0]) == [[0, 0, 0]]


def test_our_example():
    for f in RUNGS:
        assert norm(f(EX)) == [[-4, 2, 2], [-2, 0, 2]]
    assert sorted(EX) == SORTED
    # the cover and the problem cards
    assert EX[1] + EX[2] + EX[0] == 0  # -2 + 0 + 2
    assert 2 + 0 + 2 == 4


def test_triple_counts_on_the_cards():
    triples = list(combinations(range(7), 3))
    assert len(triples) == 35
    hits = [t for t in triples if sum(SORTED[p] for p in t) == 0]
    assert len(hits) == 9
    assert len({tuple(SORTED[p] for p in t) for t in hits}) == 2
    assert sum(1 for t in hits if tuple(SORTED[p] for p in t) == (-4, 2, 2)) == 1
    assert sum(1 for t in hits if tuple(SORTED[p] for p in t) == (-2, 0, 2)) == 8
    # the problem card: -2, 0, 2 from the unsorted list, positions 1/6, 2/5, 0/4
    u = [(a, b, c) for a in (1, 6) for b in (2, 5) for c in (0, 4)]
    assert len(u) == 8 and all(EX[a] + EX[b] + EX[c] == 0 for a, b, c in u)
    # the cost card
    assert 3000 * 2999 * 2998 // 6 == 4_495_501_000
    assert 3000 ** 2 == 9_000_000


def test_walk_trace():
    assert trace(EX) == [
        ("eval", 0, 1, 6, -4, "left"),
        ("eval", 0, 2, 6, -4, "left"),
        ("eval", 0, 3, 6, -2, "left"),
        ("eval", 0, 4, 6, -2, "left"),
        ("eval", 0, 5, 6, 0, "match"),
        ("eval", 1, 2, 6, -2, "left"),
        ("eval", 1, 3, 6, 0, "match"),
        ("skip_left", 1, 4),
        ("skip_dup", 2),
        ("eval", 3, 4, 6, 2, "right"),
        ("eval", 3, 4, 5, 2, "right"),
        ("skip_dup", 4),
    ]
    # nine checks of a pair, one skip after a match, two skipped first numbers
    ev = trace(EX)
    assert sum(e[0] == "eval" for e in ev) == 9
    assert [e[0] for e in ev].count("skip_dup") == 2 and [e[0] for e in ev].count("skip_left") == 1
    # the last two positions are never a first number: they need two numbers to their right
    assert max(e[1] for e in ev) == 4 and len(SORTED) - 2 == 5


def test_why_it_works_numbers():
    # the first number is the smallest of its triple: every answer is found with its smallest number first
    for t in three_sum(EX):
        assert t == sorted(t)
    # the pair for -4 must add to 4
    assert -(-4) == 4 and 2 + 2 == 4


def test_watch_out_bugs():
    # no skipping: the same triple twice
    out = three_sum_no_skip(EX)
    assert out == [[-4, 2, 2], [-2, 0, 2], [-2, 0, 2], [-2, 0, 2], [-2, 0, 2]]
    assert out.count([-2, 0, 2]) == 4 and len(out) == 5
    # compare with the next number: loses real answers
    assert three_sum_skip_next([0, 0, 0]) == []
    assert three_sum_skip_next([-2, -2, 4]) == []
    assert three_sum([-2, -2, 4]) == [[-2, -2, 4]]


def test_edges():
    for f in RUNGS:
        assert f([0, 0, 0, 0]) == [[0, 0, 0]]
        assert f([1, 2, 3]) == []
        assert f([-1, -2, -3]) == []
        assert f([-1, 0, 1]) == [[-1, 0, 1]]
        assert f([0, 0, 0]) == [[0, 0, 0]]
        assert norm(f([-2, -2, 4])) == [[-2, -2, 4]]
        assert f([100000, -100000, 0]) == [[-100000, 0, 100000]]
        assert f([5, 5, 5, -10]) == [[-10, 5, 5]]
        assert f([5, 5, 5, -9]) == []
        assert norm(f([-1, -1, -1, 2, 2, 2])) == [[-1, -1, 2]]
    # a long list with many repeats stays fast and correct
    assert three_sum([0] * 3000) == [[0, 0, 0]]
    big = [-1, 0, 1] * 1000
    assert norm(three_sum(big)) == [[-1, 0, 1], [0, 0, 0]]


def test_pairs_helper():
    # the pair search for the first number -4 on the sorted list: needs 4
    assert list(pairs(SORTED, 1, 4)) == [(5, 6)]
    # for -2 at position 1: needs 2, the repeat 0 and 2 is skipped
    assert list(pairs(SORTED, 2, 2)) == [(3, 6)]
    assert list(pairs([1, 1, 1, 1], 0, 2)) == [(0, 3)]


def test_trace_rebuilds_the_answer():
    rng = random.Random(7)
    for _ in range(500):
        nums = [rng.randint(-4, 4) for _ in range(rng.randint(3, 11))]
        a = sorted(nums)
        got = [[a[e[1]], a[e[2]], a[e[3]]] for e in trace(nums) if e[0] == "eval" and e[5] == "match"]
        assert got == three_sum(nums)


def test_input_not_changed():
    nums = [3, -1, -2, 0]
    three_sum(nums)
    assert nums == [3, -1, -2, 0]


def test_random_against_brute():
    rng = random.Random(15)
    for _ in range(3000):
        n = rng.randint(3, 12)
        hi = rng.choice([1, 2, 4, 9, 100000])
        nums = [rng.randint(-hi, hi) for _ in range(n)]
        exp = norm(three_sum_brute(nums))
        got = three_sum(nums)
        assert norm(got) == exp
        assert len(got) == len(exp)  # no repeated triples
        assert norm(three_sum_hash(nums)) == exp
        assert all(sum(t) == 0 for t in got)
        assert three_sum(nums) == three_sum(list(reversed(nums)))  # sorted first, so order does not matter

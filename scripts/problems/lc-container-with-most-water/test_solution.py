import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import area, max_area, max_area_brute, trace  # noqa: E402

EX = [3, 4, 7, 2, 9, 5, 8]  # the short's example
RUNGS = [max_area_brute, max_area]


def move_taller(h):
    """The bug on the Watch out card: move the taller line instead."""
    left, right, best = 0, len(h) - 1, 0
    while left < right:
        best = max(best, area(h, left, right))
        if h[left] > h[right]:
            left += 1
        else:
            right -= 1
    return best


def move_left_on_tie(h):
    """The other tie-break: on equal heights move left instead of right."""
    left, right, best = 0, len(h) - 1, 0
    while left < right:
        best = max(best, area(h, left, right))
        if h[left] <= h[right]:
            left += 1
        else:
            right -= 1
    return best


def test_official_examples():
    for f in RUNGS:
        assert f([1, 8, 6, 2, 5, 4, 8, 3, 7]) == 49
        assert f([1, 1]) == 1


def test_our_example():
    for f in RUNGS:
        assert f(EX) == 28
    pairs = {(i, j): area(EX, i, j) for i in range(7) for j in range(i + 1, 7)}
    assert len(pairs) == 21
    assert max(pairs, key=pairs.get) == (2, 6)
    assert [p for p, a in pairs.items() if a == 28] == [(2, 6)]
    # the trade-off card: two tallest lines, the widest pair, the best pair
    assert sorted(EX)[-2:] == [8, 9] and area(EX, 4, 6) == 16
    assert area(EX, 0, 6) == 18 and area(EX, 1, 4) == 12
    # think first: the taller end line grows from 8 to 9, the shorter from 3 to 5
    assert area([3, 4, 7, 2, 9, 5, 9], 0, 6) == 18
    assert area([5, 4, 7, 2, 9, 5, 8], 0, 6) == 30


def test_walk_trace():
    assert trace(EX) == [
        (0, 6, 3, 18, 18, "left"),
        (1, 6, 4, 20, 20, "left"),
        (2, 6, 7, 28, 28, "left"),
        (3, 6, 2, 6, 28, "left"),
        (4, 6, 8, 16, 28, "right"),
        (4, 5, 5, 5, 28, "right"),
    ]


def test_why_it_works_numbers():
    # step one: line 0 (height 3) is shorter; its closer partners all hold less than 18
    assert [area(EX, 0, j) for j in range(5, 0, -1)] == [15, 12, 6, 6, 3]
    assert all(min(EX[0], EX[j]) <= EX[0] and j < 6 for j in range(1, 6))
    # the taller line 8 still has better containers with closer partners
    assert max(area(EX, i, 6) for i in range(1, 6)) == 28
    assert area(EX, 1, 6) == 20


def test_grid_is_covered():
    # each step measures one pair and rules out a whole row or column of the pair table
    n = len(EX)
    alive = {(i, j) for i in range(n) for j in range(i + 1, n)}
    measured, ruled_out = [], []
    for left, right, _, a, _, side in trace(EX):
        measured.append((left, right))
        alive.discard((left, right))
        if side == "left":
            gone = {(left, j) for j in range(left + 1, right)}
        else:
            gone = {(i, right) for i in range(left + 1, right)}
        # every ruled-out pair is no bigger than the pair just measured
        assert all(area(EX, i, j) <= a for i, j in gone)
        ruled_out.append(sorted(gone & alive))
        alive -= gone
    assert not alive
    assert len(measured) == 6 and sum(len(g) for g in ruled_out) == 15
    assert [len(g) for g in ruled_out] == [5, 4, 3, 2, 1, 0]


def test_watch_out_bug():
    assert move_taller(EX) == 18
    rng = random.Random(3)
    wrong = sum(move_taller(h) != max_area_brute(h) for h in
                ([rng.randint(0, 9) for _ in range(rng.randint(2, 9))] for _ in range(500)))
    assert wrong > 0


def test_edges():
    for f in RUNGS:
        assert f([0, 0]) == 0
        assert f([0, 5]) == 0
        assert f([7, 3]) == 3
        assert f([5, 5, 5, 5]) == 15
        assert f([1, 2, 3, 4, 5]) == 6
        assert f([5, 4, 3, 2, 1]) == 6
        assert f([10000] * 2) == 10000
        assert f([0] * 10) == 0
    big = [10000] * 100000
    assert max_area(big) == 10000 * 99999


def test_random_against_brute():
    rng = random.Random(11)
    for _ in range(3000):
        n = rng.randint(2, 14)
        hi = rng.choice([1, 3, 9, 10000])
        h = [rng.randint(0, hi) for _ in range(n)]
        exp = max_area_brute(h)
        assert max_area(h) == exp
        assert move_left_on_tie(h) == exp  # either tie-break is safe
        st = trace(h)
        assert len(st) == n - 1 and st[-1][4] == exp

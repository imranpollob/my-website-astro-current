import itertools
import math
import random

from backtracking import (safe, place, solve_queens, pick, combo_sum,
                          queens_trace, count_checks, combo_trace)


# ---------- brute force ----------

def attacks(r1, c1, r2, c2):
    return r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2)


def brute_queens(n):
    """Every way to put n queens on n*n squares, kept if no two attack."""
    out = []
    for squares in itertools.combinations(range(n * n), n):
        qs = [divmod(s, n) for s in squares]
        if all(not attacks(*a, *b) for a, b in itertools.combinations(qs, 2)):
            out.append([c for _, c in sorted(qs)])
    return sorted(out)


def brute_completions(n, prefix):
    out = []
    for rest in itertools.product(range(n), repeat=n - len(prefix)):
        cols = list(prefix) + list(rest)
        if all(not attacks(r1, cols[r1], r2, cols[r2]) for r1, r2 in itertools.combinations(range(n), 2)):
            out.append(cols)
    return sorted(out)


def brute_combos(nums, target):
    out = set()
    lo = min(nums)
    for k in range(1, target // lo + 1):
        for combo in itertools.combinations_with_replacement(sorted(nums), k):
            if sum(combo) == target:
                out.add(combo)
    return sorted(out)


# ---------- N queens ----------

def test_four_queens():
    assert solve_queens(4) == [[1, 3, 0, 2], [2, 0, 3, 1]]


def test_counts_match_wikipedia_table():
    # Wikipedia, Eight queens puzzle: solutions for n = 1..8
    expected = [1, 0, 0, 2, 10, 4, 40, 92]
    assert [len(solve_queens(n)) for n in range(1, 9)] == expected


def test_against_brute_force_small_boards():
    for n in range(1, 6):
        assert sorted(solve_queens(n)) == brute_queens(n)


def test_obvious_way_counts():
    assert math.comb(16, 4) == 1820
    assert math.comb(64, 8) == 4_426_165_368
    assert 8 ** 8 == 16_777_216


def test_squares_checked_matches_wikipedia():
    # Wikipedia: "Only 15,720 possible queen placements are examined" for all 92 answers
    assert count_checks(8) == 15_720


def test_safe_random_against_brute():
    rng = random.Random(1)
    for _ in range(3000):
        n = rng.randint(1, 8)
        cols = [rng.randrange(n) for _ in range(rng.randint(0, n - 1))]
        col = rng.randrange(n)
        row = len(cols)
        exp = all(not attacks(r, c, row, col) for r, c in enumerate(cols))
        assert safe(cols, col) == exp


def test_place_random_prefixes_against_brute():
    rng = random.Random(2)
    for _ in range(1500):
        n = rng.randint(1, 6)
        prefix = []
        for _ in range(rng.randint(0, n)):
            ok = [c for c in range(n) if safe(prefix, c)]
            if not ok:
                break
            prefix.append(rng.choice(ok))
        out, cols = [], list(prefix)
        place(n, cols, out)
        assert cols == prefix                       # every choice was undone
        assert sorted(out) == brute_completions(n, prefix)


def test_saved_answers_are_copies():
    out = solve_queens(6)
    assert len({id(a) for a in out}) == len(out) == 4
    assert all(len(a) == 6 for a in out)


def test_queens_trace_on_the_cards():
    ev = queens_trace(4)
    assert ev[-1] == ("found", (1, 3, 0, 2))
    assert (1, 3, 0, 2) == tuple(solve_queens(4)[0])
    places = [(e[1], e[2]) for e in ev if e[0] == "place"]
    assert places == [(0, 0), (1, 2), (1, 3), (2, 1), (0, 1), (1, 3), (2, 0), (3, 2)]
    undos = [(e[1], e[2]) for e in ev if e[0] == "undo"]
    assert undos == [(1, 2), (2, 1), (1, 3), (0, 0)]
    dead = [e[1] for e in ev if e[0] == "dead"]
    assert dead == [2, 3, 2, 1]
    rejects = [(e[1], e[2]) for e in ev if e[0] == "reject"]
    assert rejects == [(1, 0), (1, 1), (2, 0), (2, 1), (2, 2), (2, 3), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3),
                       (2, 2), (2, 3), (1, 0), (1, 1), (1, 2), (3, 0), (3, 1)]
    # the full trace finds both answers
    full = queens_trace(4, stop_at_first=False)
    assert [e[1] for e in full if e[0] == "found"] == [(1, 3, 0, 2), (2, 0, 3, 1)]


# ---------- combination sum ----------

def test_combo_example():
    assert combo_sum([2, 3, 4], 6) == [[2, 2, 2], [2, 4], [3, 3]]


def test_combo_edges():
    assert combo_sum([2, 4], 1) == []
    assert combo_sum([1, 2, 3], 5) == [[1, 1, 1, 1, 1], [1, 1, 1, 2], [1, 1, 3], [1, 2, 2], [2, 3]]
    assert combo_sum([5], 5) == [[5]]
    assert combo_sum([3], 0) == [[]]


def test_combo_random_against_brute():
    rng = random.Random(3)
    for _ in range(2000):
        nums = rng.sample(range(1, 10), rng.randint(1, 4))
        target = rng.randint(1, 16)
        path = []
        got = combo_sum(nums, target)
        assert sorted(tuple(sorted(c)) for c in got) == brute_combos(nums, target)
        assert len(set(tuple(sorted(c)) for c in got)) == len(got)   # no repeats
        out = []
        pick(sorted(nums), target, 0, path, out)
        assert path == []


def test_combo_trace_on_the_cards():
    ev = combo_trace([2, 3, 4], 6)
    assert [e[1] for e in ev if e[0] == "found"] == [(2, 2, 2), (2, 4), (3, 3)]
    assert [e[1] for e in ev if e[0] == "reject"] == [(2, 2, 3), (2, 2, 4), (2, 3, 3), (2, 3, 4), (3, 4), (4, 4)]
    assert [e[1] for e in ev if e[0] == "place"] == [(2,), (2, 2), (2, 2, 2), (2, 3), (2, 4), (3,), (3, 3), (4,)]

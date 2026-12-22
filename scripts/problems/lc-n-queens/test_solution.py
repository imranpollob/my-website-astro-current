"""Tests for the N-Queens short: official examples, the edge cases, the exact traces the walks show,
every number on the cards, and 1,000+ random boards comparing the set test with the scan and with
a plain pairwise check. (The input has only nine values, so the random cases are part-filled boards.)"""
import os
import random
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solution  # noqa: E402
from solution import attacks, draw, looks, safe, solve_every_board, solve_n_queens, solve_scan, trace  # noqa: E402

RUNGS = [solve_every_board, solve_scan, solve_n_queens]
OEIS = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40, 8: 92, 9: 352}   # A000170


# ---------- the official examples ----------
@pytest.mark.parametrize("f", RUNGS)
def test_official_examples(f):
    want = [[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]]
    assert sorted(f(4)) == sorted(want)
    assert f(1) == [["Q"]]


@pytest.mark.parametrize("f", RUNGS)
def test_two_and_three_have_no_answer(f):
    assert f(2) == [] and f(3) == []


# ---------- all sizes ----------
@pytest.mark.parametrize("n", [1, 2, 3, 4, 5, 6])
def test_rungs_agree_with_the_brute_force(n):
    assert solve_every_board(n) == solve_scan(n) == solve_n_queens(n)


@pytest.mark.parametrize("n", range(1, 10))
def test_counts_and_every_board(n):
    got = solve_n_queens(n)
    assert got == solve_scan(n)
    assert len(got) == OEIS[n] and len({tuple(b) for b in got}) == len(got)
    for b in got:
        qs = [(r, c) for r, row in enumerate(b) for c, x in enumerate(row) if x == "Q"]
        assert len(b) == n and all(len(row) == n and set(row) <= {"Q", "."} for row in b)
        assert len(qs) == n and not any(attacks(*p, *q) for i, p in enumerate(qs) for q in qs[:i])


# ---------- random part-filled boards ----------
def test_random_boards_set_test_equals_scan_equals_pairwise():
    rng = random.Random(51)
    seen = {True: 0, False: 0}
    for _ in range(3000):
        n = rng.randint(1, 9)
        queens = []
        for _ in range(rng.randint(0, n - 1)):
            ok = [c for c in range(n) if safe(queens, c)]
            if not ok:
                break
            queens.append(rng.choice(ok))
        r = len(queens)
        cols, down, up = set(queens), {i - c for i, c in enumerate(queens)}, {i + c for i, c in enumerate(queens)}
        assert len(cols) == len(down) == len(up) == r      # no two placed queens share a line
        for c in range(n):
            by_sets = not (c in cols or r - c in down or r + c in up)
            by_pairs = not any(attacks(r, c, i, q) for i, q in enumerate(queens))
            assert by_sets == safe(queens, c) == by_pairs
            assert looks(queens, c) <= r
            seen[by_sets] += 1
        if r:                                              # taking the last queen back frees only its lines
            c = queens[-1]
            rest = queens[:-1]
            assert cols - {c} == set(rest)
            assert down - {r - 1 - c} == {i - q for i, q in enumerate(rest)}
            assert up - {r - 1 + c} == {i + q for i, q in enumerate(rest)}
    assert min(seen.values()) > 1000


def test_diagonal_numbers():
    for r in range(5):
        for c in range(5):
            for r2 in range(5):
                for c2 in range(5):
                    if (r, c) != (r2, c2):
                        on_diag = abs(r - r2) == abs(c - c2)
                        assert on_diag == (r - c == r2 - c2 or r + c == r2 + c2)


# ---------- the numbers on the cards ----------
def test_boards_and_bad_starts():
    assert 5 ** 5 == 3125 and 5 ** 3 == 125 and 9 ** 9 == 387_420_489
    assert sum(attacks(0, a, 1, b) for a in range(5) for b in range(5)) == 13


class CountingSet(set):
    lookups = 0

    def __contains__(self, x):
        CountingSet.lookups += 1
        return set.__contains__(self, x)


def measure(n, monkeypatch):
    """Run the real rungs, counting squares tested, queens looked at and set lookups."""
    count = {"squares": 0, "looks": 0}

    def counted(queens, c, real=solution.safe):
        count["squares"] += 1
        count["looks"] += looks(queens, c)
        return real(queens, c)

    with monkeypatch.context() as m:
        m.setattr(solution, "safe", counted)
        solve_scan(n)
        CountingSet.lookups = 0
        m.setattr(solution, "set", CountingSet, raising=False)
        solve_n_queens(n)
    return count["squares"], count["looks"], CountingSet.lookups


def test_costs_on_the_cards(monkeypatch):
    assert measure(8, monkeypatch)[0] == 15_720            # the figure on Wikipedia
    assert measure(9, monkeypatch) == (72_378, 243_009, 110_963)
    ratios = [b / c for _, b, c in (measure(n, monkeypatch) for n in range(5, 10))]
    assert ratios == sorted(ratios) and ratios[-1] > 2     # the gap widens


def test_looks_card():
    assert [looks([0, 2, 4, 1], c) for c in range(5)] == [1, 4, 2, 4, 1]      # twelve in all
    assert [safe([0, 2, 4, 1], c) for c in range(5)] == [False, False, False, True, False]


# ---------- the walks ----------
def test_key_idea_walk():
    """Rows zero to three hold 1 4 0 3, and row four is dead. Two queens are taken back."""
    ev = trace(5)
    i = next(k for k, e in enumerate(ev) if e[0] == "place" and e[1:] == (3, 3) and ev[k - 4][:3] == ("place", 2, 0))
    assert [e[:3] for e in ev[i + 1:i + 7]] == [("skip", 4, 0), ("skip", 4, 1), ("skip", 4, 2), ("skip", 4, 3),
                                                ("skip", 4, 4), ("dead", 4)]
    j = next(k for k in range(i, len(ev)) if ev[k][0] == "found")
    after = [e[:3] for e in ev[i + 7:j] if e[0] != "skip"]
    assert after == [("undo", 3, 3), ("undo", 2, 0), ("place", 2, 2), ("place", 3, 0), ("place", 4, 3)]
    assert ev[j] == ("found", (1, 4, 2, 0, 3))


def test_walk_one():
    ev = trace(5)
    i = ev.index(("found", (0, 2, 4, 1, 3)))
    assert ev[:i] == [("place", 0, 0), ("skip", 1, 0, "col"), ("skip", 1, 1, "down"), ("place", 1, 2),
                      ("skip", 2, 0, "col"), ("skip", 2, 1, "up"), ("skip", 2, 2, "col"), ("skip", 2, 3, "down"),
                      ("place", 2, 4), ("skip", 3, 0, "col"), ("place", 3, 1),
                      ("skip", 4, 0, "col"), ("skip", 4, 1, "col"), ("skip", 4, 2, "col"), ("place", 4, 3)]
    assert draw([0, 2, 4, 1, 3], 5) == ["Q....", "..Q..", "....Q", ".Q...", "...Q."] == solve_n_queens(5)[0]


def test_walk_two():
    ev = trace(5)
    i = ev.index(("found", (0, 2, 4, 1, 3)))
    j = ev.index(("found", (0, 3, 1, 4, 2)))
    part = [e[:3] for e in ev[i + 1:j] if e[0] != "skip"]
    assert part == [("undo", 4, 3), ("undo", 3, 1), ("undo", 2, 4), ("undo", 1, 2),
                    ("place", 1, 3), ("place", 2, 1), ("place", 3, 4), ("place", 4, 2)]
    assert sum(e[0] == "found" for e in ev) == 10


def test_the_bug_loses_answers():
    def answers(n):
        return [e[1] for e in trace(n, free_up=False) if e[0] == "found"]
    assert answers(1) == [(0,)]                            # the bug does not show
    assert answers(5) == [(0, 2, 4, 1, 3)]                 # one answer instead of ten
    for n in range(1, 8):
        assert [e[1] for e in trace(n) if e[0] == "found"] == [tuple(r.index("Q") for r in b) for b in solve_n_queens(n)]

"""Tests for the Word Search short: official examples, our own, edge cases, the exact traces the
walks show, the numbers on the cost cards, and 1,000+ random cases against the brute force."""
import os
import random
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (BIG_BOARD, BIG_WORD, count_calls, count_enters, count_paths, count_steps, exist,  # noqa: E402
                       exist_all_paths, exist_no_restore, exist_with_check, exist_with_set, reach_paths, trace)

RUNGS = [exist_all_paths, exist_with_set, exist, exist_with_check]


def grid(rows):
    return [list(r) for r in rows]


def check(rows, word, want):
    for f in RUNGS:
        b = grid(rows)
        assert f(b, word) is want, (f.__name__, rows, word)
        assert b == grid(rows), f"{f.__name__} left the board changed"


OFFICIAL = ["ABCE", "SFCS", "ADEE"]


@pytest.mark.parametrize("word,want", [("ABCCED", True), ("SEE", True), ("ABCB", False)])
def test_official_examples(word, want):
    check(OFFICIAL, word, want)


# ---------- our example and the rules ----------
BOARD = ["TDLI", "CHMH", "PILC"]


def test_child_is_found_and_pip_is_not():
    check(BOARD, "CHILD", True)
    check(BOARD, "PIP", False)       # one p only: a cell is never used twice
    check(BOARD, "CHILL", False)
    assert reach_paths(grid(BOARD), "CHILD") == [[(2, 3), (1, 3), (0, 3), (0, 2), (0, 1)]]


def test_corner_touch_does_not_join():
    check(BOARD, "TH", False)        # t and h touch only at a corner
    check(BOARD, "HT", False)
    check(BOARD, "TD", True)


def test_edges():
    check(["A"], "A", True)
    check(["A"], "B", False)
    check(["A"], "AA", False)
    check(["AB"], "BA", True)
    check(["AB"], "ABA", False)
    check(["A", "B"], "BA", True)
    check(["AB", "CD"], "ABDC", True)
    check(["AB", "CD"], "ABCD", False)      # A-B-C is a corner step
    check(["Ab"], "ab", False)              # case matters
    check(["Ab"], "Ab", True)
    check(["AB", "CD"], "ABDCA", False)     # five letters on four cells


def test_word_longer_than_the_grid_is_always_no():
    rnd = random.Random(4)
    for _ in range(50):
        r, c = rnd.randint(1, 3), rnd.randint(1, 3)
        b = [[rnd.choice("AB") for _ in range(c)] for _ in range(r)]
        check(["".join(row) for row in b], "A" * (r * c + 1), False)


# ---------- the exact numbers and traces the figures show ----------
def test_trace_of_child():
    ev = trace(grid(BOARD), "CHILD")
    kinds = [e[0] for e in ev]
    assert kinds.count("start") == 2 and kinds.count("enter") == 9 and kinds[-1] == "found"
    first = ev[:ev.index(("start", 2, 3))]
    assert [e[1:3] for e in first if e[0] == "enter"] == [(1, 0), (1, 1), (2, 1), (2, 2)]
    assert [e[1:3] for e in first if e[0] == "leave"] == [(2, 2), (2, 1), (1, 1), (1, 0)]
    # at the l (2,2) the d is wanted: right is c, down is the edge, left is the used i, up is m
    at_l = [e for e in first if e[0] == "reject" and e[3] == 4]
    assert [(e[1], e[2], e[4]) for e in at_l] == [(2, 3, "letter"), (3, 2, "edge"), (2, 1, "used"), (1, 2, "letter")]
    second = ev[ev.index(("start", 2, 3)):]
    assert [e[1:3] for e in second if e[0] == "enter"] == [(2, 3), (1, 3), (0, 3), (0, 2), (0, 1)]
    assert not any(e[0] == "leave" for e in second)


def test_trace_of_pip():
    ev = trace(grid(BOARD), "PIP")
    assert [e for e in ev if e[0] == "enter"] == [("enter", 2, 0, 0), ("enter", 2, 1, 1)]
    assert ("reject", 2, 0, 2, "used") in ev and ev[-1][0] == "leave"


def test_the_path_counts():
    b = grid(BOARD)
    assert [count_paths(b, n) for n in range(1, 6)] == [12, 34, 68, 138, 220]
    assert count_steps(b, 5) == 472
    assert count_steps(b, 5, (1, 0)) == 38
    # the cost card for the example: a word that is not on the board
    assert exist(grid(BOARD), "CHILL") is False
    assert count_enters(b, "CHILL") == 8
    assert count_enters(b, "CHILD") == 9


def test_paths_from_the_left_c_by_first_step():
    b = grid(BOARD)
    firsts = {}

    def go(p):
        if len(p) == 5:
            firsts[p[1]] = firsts.get(p[1], 0) + 1
            return
        r, c = p[-1]
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            n = (r + dr, c + dc)
            if 0 <= n[0] < 3 and 0 <= n[1] < 4 and n not in p:
                go(p + [n])

    go([(1, 0)])
    assert firsts == {(1, 1): 10, (2, 0): 4, (0, 0): 4} and sum(firsts.values()) == 18


def test_the_restore_bug():
    b = grid(["TOP", "NET"])
    check(["TOP", "NET"], "TENT", True)
    assert exist_no_restore(b, "TENT") is False
    ev = trace(grid(["TOP", "NET"]), "TENT")
    assert ev[:5] == [("start", 0, 0), ("enter", 0, 0, 0), ("reject", 0, 1, 1, "letter"),
                      ("reject", 1, 0, 1, "letter"), ("reject", 0, -1, 1, "edge")]
    assert [e[1:3] for e in ev if e[0] == "enter"] == [(0, 0), (1, 2), (1, 1), (1, 0), (0, 0)]
    # with the child grid the bug stays hidden, so the card uses the small grid
    assert exist_no_restore(grid(BOARD), "CHILD") is True


# ---------- the cost cards (slow: real sizes) ----------
def test_cost_numbers_at_the_limits():
    big = [list("AAAAAA") for _ in range(6)]
    assert count_paths(big, 15) == 1_863_024
    assert count_steps(big, 15) == 4_120_732
    b = grid(BIG_BOARD)
    assert exist(b, BIG_WORD) is False and b == grid(BIG_BOARD)
    assert count_enters(b, BIG_WORD) == 20


def test_all_a_board_beats_the_cut_and_the_check_stops_it():
    b = [list("AAAAAA") for _ in range(6)]
    word = "A" * 14 + "B"
    assert count_enters(b, word) == 2_257_708
    assert exist_with_check(b, word) is False
    assert exist_with_check([list("AAAAAA") for _ in range(6)], "A" * 15) is True


def test_check_counts_each_letter():
    check(["AB"], "AAB", False)      # two a's wanted, one found
    check(["AAB"], "AAB", True)
    check(["ABA"], "AAB", False)     # two a's and one b, but the a's are not next to each other
    check(["ABA"], "ABA", True)
    for f in (exist_with_check,):
        assert f(grid(["AB"]), "AAB") is False


# ---------- random: every rung against the brute force ----------
def brute(b, word):
    """Independent truth: collect every path that spells the word (reach_paths)."""
    return bool(reach_paths(b, word))


def test_random_against_brute_force():
    rnd = random.Random(2026)
    n_true = 0
    for _ in range(3000):
        rows, cols = rnd.randint(1, 4), rnd.randint(1, 4)
        alphabet = rnd.choice(["AB", "ABC", "ABCD", "Ab"])
        b = [[rnd.choice(alphabet) for _ in range(cols)] for _ in range(rows)]
        word = "".join(rnd.choice(alphabet) for _ in range(rnd.randint(1, 7)))
        want = brute(grid(["".join(r) for r in b]), word)
        n_true += want
        for f in RUNGS:
            copy = [r[:] for r in b]
            assert f(copy, word) is want, (f.__name__, b, word)
            assert copy == b
    assert 300 < n_true < 2700      # both answers are well covered


def test_random_with_planted_words():
    rnd = random.Random(7)
    for _ in range(1000):
        rows, cols = rnd.randint(2, 5), rnd.randint(2, 5)
        b = [[rnd.choice("ABCDE") for _ in range(cols)] for _ in range(rows)]
        r, c = rnd.randrange(rows), rnd.randrange(cols)
        path = [(r, c)]
        for _ in range(rnd.randint(0, 6)):
            nb = [(r + dr, c + dc) for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0))
                  if 0 <= r + dr < rows and 0 <= c + dc < cols and (r + dr, c + dc) not in path]
            if not nb:
                break
            r, c = rnd.choice(nb)
            path.append((r, c))
        word = "".join(b[x][y] for x, y in path)
        if rnd.random() < 0.4:
            i = rnd.randrange(len(word))
            word = word[:i] + rnd.choice("ABCDE") + word[i + 1:]
        want = brute([r_[:] for r_ in b], word)
        for f in RUNGS:
            copy = [r_[:] for r_ in b]
            assert f(copy, word) is want, (f.__name__, b, word)


def test_calls_never_exceed_the_obvious_way():
    rnd = random.Random(11)
    for _ in range(300):
        rows, cols = rnd.randint(1, 4), rnd.randint(1, 4)
        b = [[rnd.choice("ABC") for _ in range(cols)] for _ in range(rows)]
        word = "".join(rnd.choice("ABC") for _ in range(rnd.randint(1, 6)))
        assert count_enters(b, word) <= count_steps(b, len(word))
        assert count_calls(b, word) >= count_enters(b, word)

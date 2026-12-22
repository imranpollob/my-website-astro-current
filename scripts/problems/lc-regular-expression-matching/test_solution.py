import random
import re

import pytest

from solution import (is_match, is_match_by_index, is_match_expand, is_match_greedy, is_match_memo,
                      is_match_plain, memo_calls, plain_calls, plain_patterns, plain_trace,
                      split_pieces, table, walk_back)

RUNGS = [is_match_expand, is_match_plain, is_match_memo, is_match, is_match_by_index]
FAST = [is_match_memo, is_match, is_match_by_index]
WORD, PAT = "tree", "x*t.*e"
Y, N = True, False


# ---------- official examples ----------
@pytest.mark.parametrize("s,p,want", [("aa", "a", N), ("aa", "a*", Y), ("ab", ".*", Y)])
def test_official(s, p, want):
    for f in RUNGS:
        assert f(s, p) is want, f.__name__


# ---------- the cards ----------
@pytest.mark.parametrize("s,p,want", [
    ("tree", "x*t.*e", Y),                       # the main example
    ("tree", "t.e*", Y), ("try", "t.e*", N),     # the first problem card
    ("tr", "t.e*", Y),
    ("go", "g*go", Y),                           # quiz: the star must take none
    ("word", ".*", Y), ("ooo", ".*", Y),         # quiz: any word
    ("ooo", "xo*o*", N),                         # the cost card
    ("tree", "t.*", Y), ("tree", "tre", N)])
def test_card_examples(s, p, want):
    for f in RUNGS:
        assert f(s, p) is want, f.__name__


def test_go_star_takes_none():
    assert walk_back("go", "g*go") == [(2, 3, "plain"), (1, 2, "plain"), (0, 1, "none")]


def test_pieces():
    assert split_pieces(PAT) == ["x*", "t", ".*", "e"] and len(PAT) == 6
    assert split_pieces("o*" * 10) == ["o*"] * 10


def test_greedy_is_wrong_here():
    assert is_match_greedy(WORD, PAT) is N and is_match(WORD, PAT) is Y


def test_every_count_card():
    pats = plain_patterns(WORD, PAT)
    assert len(pats) == 25 and len(set(pats)) == 25
    assert [p for p in pats if is_match(WORD, p)] == ["t..e"]
    assert 21 ** 10 == 16_679_880_978_201


def test_recursion_walk():
    assert plain_trace(WORD, PAT) == [
        (4, 4, Y), (3, 3, Y), (3, 2, N), (2, 3, Y), (2, 2, N), (1, 3, Y), (1, 2, Y), (0, 1, Y), (0, 0, Y)]


def test_repeats_card():
    log = [(i, j) for i, j, _ in plain_trace("ooo", "xo*o*")]
    assert log[0] == (3, 3) and log.count((2, 2)) == 2 and len(log) == 24


def test_grid_walk():
    assert table(WORD, PAT) == [
        [Y, Y, N, N, N],
        [N, N, Y, Y, N],
        [N, N, N, Y, N],
        [N, N, N, Y, Y],
        [N, N, N, Y, Y]]


def test_walk_back():
    assert walk_back(WORD, PAT) == [
        (4, 4, "plain"), (3, 3, "take"), (2, 3, "take"), (1, 3, "none"), (1, 2, "plain"), (0, 1, "none")]


def test_top_row_bug():
    assert table(WORD, PAT, top_row=False)[-1][-1] is N
    assert table(WORD, PAT)[-1][-1] is Y


def test_cost_card():
    s, p = "x" + "o" * 19, "o*" * 10
    assert len(s) == len(p) == 20
    assert is_match(s, p) is N
    assert plain_calls(s, p) == 50_075_024
    assert memo_calls(s, p) == 391
    assert 21 * 11 == 231


def test_empty_prefixes():
    assert table("tree", "x*y*z*")[0] == [Y, Y, Y, Y]
    assert table("tree", "x*yz*")[0] == [Y, Y, N, N]


# ---------- random ----------
def random_case(rng, letters, most_s, most_p):
    s = "".join(rng.choice(letters) for _ in range(rng.randint(1, most_s)))
    p = ""
    for _ in range(rng.randint(1, most_p)):
        p += rng.choice(letters + ".") + rng.choice(["", "", "*"])
    return s, p


def test_random_all_rungs_against_re():
    rng = random.Random(10)
    seen = [0, 0]
    for _ in range(4000):
        s, p = random_case(rng, "abc"[: rng.randint(1, 3)], 5, 5)
        want = re.fullmatch(p, s) is not None
        seen[want] += 1
        for f in RUNGS:
            assert f(s, p) is want, (f.__name__, s, p)
    assert min(seen) > 800                       # both answers are well covered


def test_random_fast_rungs_at_the_limits():
    rng = random.Random(20)
    for _ in range(1500):
        s, p = random_case(rng, "ab", 20, 10)
        want = is_match(s, p)
        assert all(f(s, p) is want for f in FAST), (s, p)


def test_random_walk_back_and_counts():
    rng = random.Random(30)
    for _ in range(1500):
        s, p = random_case(rng, "ab", 6, 5)
        assert plain_calls(s, p) == len(plain_trace(s, p)), (s, p)
        if is_match(s, p):
            pieces, took = split_pieces(p), {}
            for i, j, move in walk_back(s, p):
                if move != "none":
                    took[j] = s[i - 1] + took.get(j, "")
            assert "".join(took.get(j, "") for j in range(1, len(pieces) + 1)) == s
            for j, piece in enumerate(pieces, 1):
                got = took.get(j, "")
                assert piece.endswith("*") or len(got) == 1
                assert all(piece[0] in (c, ".") for c in got)

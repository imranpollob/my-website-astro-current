import os
import random
import subprocess
import sys

import pytest

from solution import (apply_path, edit_path, memo_calls, min_distance, min_distance_memo,
                      min_distance_plain, min_distance_rows, min_distance_search, mismatch_calls,
                      one_edit_away, plain_calls, table)

RUNGS = [min_distance_search, min_distance_plain, min_distance_memo, min_distance, min_distance_rows]
NO_SEARCH = RUNGS[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
LOWER = "abcdefghijklmnopqrstuvwxyz"


def brute(a, b):
    """Independent check: cheapest way to line the two words up, read from the front."""
    if not a or not b:
        return len(a) + len(b)
    return min(brute(a[1:], b[1:]) + (a[0] != b[0]), brute(a[1:], b) + 1, brute(a, b[1:]) + 1)


# ---------- official examples ----------
def test_official_horse():
    for f in RUNGS:
        assert f("horse", "ros") == 3, f.__name__


def test_official_intention():
    # the search over real words is far too slow for five edits on nine letters
    for f in NO_SEARCH:
        assert f("intention", "execution") == 5, f.__name__


# ---------- the main example ----------
def test_main_example():
    for f in RUNGS:
        assert f("store", "tones") == 3, f.__name__
    assert brute("store", "tones") == 3


def test_shown_edit_path():
    path = edit_path("store", "tones")
    assert path == [(1, 0, "delete"), (2, 1, "keep"), (3, 2, "keep"), (4, 3, "replace"),
                    (5, 4, "keep"), (5, 5, "insert")]
    assert apply_path("store", "tones", path) == ["tore", "tone", "tones"]


def test_position_by_position_is_worse():
    # the second problem card: replacing each position costs five edits
    assert sum(x != y for x, y in zip("store", "tones")) == 5


# ---------- the cards' smaller questions ----------
def test_same_last_letter():
    assert min_distance("store", "tone") == min_distance("stor", "ton") == 2


def test_three_moves_on_the_last_letter():
    insert = min_distance("store", "tone")      # then add s
    delete = min_distance("stor", "tones")      # drop e first
    replace = min_distance("stor", "tone")      # turn e into s
    assert (insert, delete, replace) == (2, 4, 3)
    assert 1 + min(insert, delete, replace) == min_distance("store", "tones") == 3


def test_table_on_the_walk():
    assert table("store", "tones") == [
        [0, 1, 2, 3, 4, 5],
        [1, 1, 2, 3, 4, 4],
        [2, 1, 2, 3, 4, 5],
        [3, 2, 1, 2, 3, 4],
        [4, 3, 2, 2, 3, 4],
        [5, 4, 3, 3, 2, 3]]


def test_neighbour_card_cells():
    dp = table("store", "tones")
    # o meets o: copy the diagonal
    assert "store"[2] == "tones"[1] and dp[3][2] == dp[2][1] == 1
    # r meets n: one plus the smallest of diagonal, above, left
    assert "store"[3] != "tones"[2]
    assert (dp[3][2], dp[3][3], dp[4][2], dp[4][3]) == (1, 2, 2, 2)


# ---------- operations, not only numbers ----------
def test_one_sided_operations():
    assert [op for *_, op in edit_path("ab", "a")] == ["keep", "delete"]
    assert [op for *_, op in edit_path("a", "ab")] == ["keep", "insert"]
    assert [op for *_, op in edit_path("a", "b")] == ["replace"]
    # delete comes from the cell above, insert from the cell to the left
    down = table("ab", "a")
    assert down[2][1] == down[1][1] + 1
    right = table("a", "ab")
    assert right[1][2] == right[1][1] + 1


def test_path_turns_word1_into_word2():
    rng = random.Random(11)
    for _ in range(1500):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 8)))
        words = apply_path(a, b, edit_path(a, b))
        assert len(words) == min_distance(a, b), (a, b)
        assert (words[-1] if words else a) == b
        for before, after in zip([a] + words, words):
            assert after in set(one_edit_away(before, "abc")), (before, after)


# ---------- empty words and limits ----------
def test_empty_words():
    for f in RUNGS:
        assert f("", "") == 0, f.__name__
        assert f("", "tones") == 5, f.__name__
        assert f("store", "") == 5, f.__name__
        assert f("same", "same") == 0, f.__name__


def test_limits():
    assert min_distance("a" * 500, "b" * 500) == 500
    assert min_distance_rows("a" * 500, "a" * 500) == 0
    assert min_distance_rows("a" * 500, "") == 500
    assert 501 * 501 == 251_001 and 500 * 500 == 250_000


def test_card_counts():
    letters = sorted(set("tones"))                        # the letters the search writes
    seen, frontier, sizes, found = {"store"}, ["store"], [], []
    for _ in range(3):
        frontier = list({new for word in frontier for new in one_edit_away(word, letters)} - seen)
        seen.update(frontier)
        sizes.append(len(frontier))
        found.append("tones" in seen)
    assert sizes == [52, 1144, 14_968] and found == [False, False, True]
    calls = plain_calls("store", "tones")
    assert sum(map(sum, calls)) == 1003 and calls[0][0] == 107 and calls[0][1] == 186
    assert calls[3][2] == 15 and calls[4][3] == 3
    assert sum(c > 0 for row in calls for c in row) == 31      # "no more than thirty six"
    assert memo_calls("store", "tones") == 59
    assert len(str(mismatch_calls(500, 500))) == 382


def test_zero_edges_bug():
    """The watch out card: leaving the first row and column at zero gives 2, not 3."""
    a, b = "store", "tones"
    dp = [[0] * 6 for _ in range(6)]
    for i in range(1, 6):
        for j in range(1, 6):
            dp[i][j] = dp[i - 1][j - 1] if a[i - 1] == b[j - 1] else 1 + min(dp[i - 1][j - 1], dp[i - 1][j], dp[i][j - 1])
    assert dp[5][5] == 2


def test_neighbours_differ_by_at_most_one():
    """The why it works card: one extra letter changes an answer by at most one."""
    rng = random.Random(9)
    for _ in range(600):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        ch = rng.choice("abc")
        assert abs(min_distance(a + ch, b) - min_distance(a, b)) <= 1
        assert abs(min_distance(a, b + ch) - min_distance(a, b)) <= 1


def test_memo_is_too_deep_at_the_limit():
    """In a plain script, with Python's default limit, 500 and 500 letters crash the memo."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); from solution import min_distance_memo\n"
            "assert sys.getrecursionlimit() == 1000\n"
            "try:\n    min_distance_memo('a' * 500, 'b' * 500)\n"
            "except RecursionError:\n    print('crash')\n"
            "else:\n    print('ok')\n")
    out = subprocess.run([sys.executable, "-c", code, HERE], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "crash"


# ---------- why the free match is safe ----------
def test_matching_last_letters_cost_nothing():
    rng = random.Random(5)
    for _ in range(800):
        a = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        b = "".join(rng.choice("abc") for _ in range(rng.randint(0, 7)))
        ch = rng.choice("abc")
        assert min_distance(a + ch, b + ch) == min_distance(a, b)


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(72)
    for _ in range(1500):
        alphabet = "abcd"[: rng.randint(1, 4)]
        a = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 5)))
        b = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 5)))
        want = brute(a, b)
        for f in RUNGS:
            assert f(a, b) == want, (f.__name__, a, b)


def test_random_fast_rungs_larger():
    rng = random.Random(7)
    for _ in range(600):
        alphabet = LOWER[: rng.randint(1, 26)]
        a = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))
        b = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 60)))
        want = min_distance(a, b)
        assert min_distance_memo(a, b) == want
        assert min_distance_rows(a, b) == want
        assert min_distance_rows(b, a) == want      # inserting one way is deleting the other
        assert abs(len(a) - len(b)) <= want <= max(len(a), len(b))

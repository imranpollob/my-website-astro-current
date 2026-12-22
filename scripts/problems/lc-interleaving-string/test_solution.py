import itertools
import math
import random

import pytest

from solution import (interleave_brute, interleave_memo, interleave_plain, interleave_table, is_interleave,
                      plain_calls, plain_trace, reach_table, row_history, same_letter_calls)

RUNGS = [interleave_brute, interleave_plain, interleave_memo, interleave_table, is_interleave]
A, B, T = "dog", "door", "dodorog"


def brute(a, b, t):
    """Independent check: the set of every merge of a and b, built by recursion on first letters."""
    def merges(x, y):
        if not x or not y:
            return {x + y}
        return {x[0] + r for r in merges(x[1:], y)} | {y[0] + r for r in merges(x, y[1:])}

    return t in merges(a, b)


def check(a, b, t, want):
    for f in RUNGS:
        assert f(a, b, t) is want, (f.__name__, a, b, t)


# ---------- official examples ----------
@pytest.mark.parametrize("a, b, t, want", [("aabcc", "dbbca", "aadbbcbcac", True),
                                           ("aabcc", "dbbca", "aadbbbaccc", False),
                                           ("", "", "", True)])
def test_official(a, b, t, want):
    check(a, b, t, want)


# ---------- our examples ----------
def test_cards():
    check(A, B, T, True)
    assert brute(A, B, T)
    check(A, B, "dgodoor", False)                    # problem card: same letters, g before any o
    assert sorted("dgodoor") == sorted(T)
    assert "dgodoor".index("g") < "dgodoor".index("o")


def test_every_share_out():
    places = list(itertools.combinations(range(7), 3))
    assert len(places) == 35
    good = [p for p in places
            if "".join(T[k] for k in p) == A and "".join(T[k] for k in range(7) if k not in p) == B]
    assert good == [(2, 5, 6)]                       # the third, sixth and seventh places


# ---------- the trace the walk cards show ----------
def test_plain_trace():
    ev = plain_trace(A, B, T)
    assert [(k, i, j) for k, i, j in ev] == [
        ("at", 0, 0), ("at", 1, 0), ("at", 2, 0), ("at", 2, 1), ("at", 2, 2), ("dead", 2, 2),
        ("dead", 2, 1), ("dead", 2, 0), ("dead", 1, 0), ("at", 0, 1), ("at", 0, 2), ("at", 1, 2),
        ("at", 2, 2), ("dead", 2, 2), ("at", 1, 3), ("at", 1, 4), ("at", 2, 4), ("at", 3, 4), ("done", 3, 4)]
    assert plain_calls(A, B, T) == 13
    visits = [(i, j) for k, i, j in ev if k == "at"]
    assert [p for p in set(visits) if visits.count(p) > 1] == [(2, 2)]
    # both routes into (2, 2) build the same four letters
    assert T[:4] == "dodo" and A[2:] == "g" and B[2:] == "or"


# ---------- the table and the row ----------
def test_table_walk():
    yes = [[int(v) for v in row] for row in reach_table(A, B, T)]
    assert yes == [[1, 1, 1, 0, 0],
                   [1, 0, 1, 1, 1],
                   [1, 1, 1, 0, 1],
                   [0, 0, 0, 0, 1]]
    # the search visits exactly the cells the table marks, on this example
    visited = {(i, j) for k, i, j in plain_trace(A, B, T) if k == "at"}
    assert visited == {(i, j) for i in range(4) for j in range(5) if yes[i][j]}
    assert len(visited) == 12


def test_row_history():
    assert [[int(v) for v in r] for r in row_history(A, B, T)] == [
        [int(v) for v in r] for r in reach_table(A, B, T)]


# ---------- the cost card ----------
def test_same_letter_calls():
    for n in range(1, 9):
        a, t = "o" * n, "o" * (2 * n - 1) + "x"
        assert plain_calls(a, a, t) == same_letter_calls(n) == math.comb(2 * n + 2, n + 1) - 1 - math.comb(2 * n, n)
        check(a, a, t, False) if n <= 6 else None
    assert same_letter_calls(3) == 49 and (3 + 1) * (3 + 1) == 16
    assert same_letter_calls(100) == math.comb(202, 101) - 1 - math.comb(200, 100)
    assert len(str(same_letter_calls(100))) == 60
    assert len(str(math.comb(200, 100))) == 59
    assert 101 * 101 == 10201


# ---------- the watch out card ----------
def no_length_check(a, b, t):
    row = [False] * (len(b) + 1)
    for i in range(len(a) + 1):
        for j in range(len(b) + 1):
            k = i + j - 1
            up = i > 0 and row[j] and a[i - 1] == t[k]
            left = j > 0 and row[j - 1] and b[j - 1] == t[k]
            row[j] = up or left or k < 0
    return row[-1]


def test_length_check_matters():
    assert no_length_check(A, B, T + "s") is True     # one letter left over, still "yes"
    for f in RUNGS:
        assert f(A, B, T + "s") is False
        assert f(A, B, "do") is False
    with pytest.raises(IndexError):
        no_length_check(A, B, T[:-1])


# ---------- limits and edges ----------
def test_edges():
    check("", "", "a", False)
    check("a", "", "a", True)
    check("", "a", "a", True)
    check("a", "", "b", False)
    check("ab", "cd", "abcd", True)
    check("ab", "cd", "cdab", True)
    check("ab", "cd", "acbd", True)
    check("ab", "cd", "badc", False)


def test_limits():
    a, b = "o" * 100, "o" * 100
    for f in (interleave_memo, interleave_table, is_interleave):
        assert f(a, b, "o" * 200) is True
        assert f(a, b, "o" * 199 + "x") is False
        assert f(a, b, "x" + "o" * 199) is False


# ---------- random ----------
def test_random():
    rng = random.Random(97)
    seen = {True: 0, False: 0}
    for _ in range(3000):
        alpha = "abc"[: rng.randint(1, 3)]
        a = "".join(rng.choice(alpha) for _ in range(rng.randint(0, 6)))
        b = "".join(rng.choice(alpha) for _ in range(rng.randint(0, 6)))
        i, j, out = 0, 0, []
        while i < len(a) or j < len(b):               # a real weave
            if j >= len(b) or (i < len(a) and rng.random() < 0.5):
                out.append(a[i]); i += 1
            else:
                out.append(b[j]); j += 1
        t = "".join(out)
        kind = rng.randint(0, 3)
        if kind == 1 and t:                           # change one letter
            k = rng.randrange(len(t))
            t = t[:k] + rng.choice("abcd") + t[k + 1:]
        elif kind == 2 and len(t) > 1:                # swap two letters
            x, y = rng.sample(range(len(t)), 2)
            c = list(t); c[x], c[y] = c[y], c[x]; t = "".join(c)
        elif kind == 3:                               # wrong length
            t = t[:-1] if t and rng.random() < 0.5 else t + rng.choice("abc")
        want = brute(a, b, t)
        seen[want] += 1
        check(a, b, t, want)
    assert seen[True] > 1000 and seen[False] > 1000, seen

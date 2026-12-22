import itertools
import random

import pytest

from solution import (first_pieces, partition, partition_every_way, partition_short_loop,
                      partition_table, table_order, walk_trace, work)

RUNGS = [partition_every_way, partition, partition_table]
MIXED = "racecarannakayak"


def norm(ways):
    return sorted(tuple(w) for w in ways)


def brute(s):
    """Independent check: every composition of len(s), palindromes tested letter by letter."""
    n = len(s)
    out = []
    for k in range(n):
        for cuts in itertools.combinations(range(1, n), k):
            edges = (0, *cuts, n)
            pieces = [s[a:b] for a, b in zip(edges, edges[1:])]
            if all(p[i] == p[len(p) - 1 - i] for p in pieces for i in range(len(p) // 2)):
                out.append(pieces)
    return out


# ---------- official examples ----------
@pytest.mark.parametrize("s, want", [
    ("aab", [["a", "a", "b"], ["aa", "b"]]),
    ("a", [["a"]]),
])
def test_official(s, want):
    for f in RUNGS:
        assert norm(f(s)) == norm(want), f.__name__


# ---------- our example, in the order the walk shows it ----------
def test_main_example():
    want = [["l", "e", "v", "e", "l"], ["l", "eve", "l"], ["level"]]
    assert partition("level") == want
    assert partition_table("level") == want
    assert norm(partition_every_way("level")) == norm(want)
    assert norm(brute("level")) == norm(want)


# ---------- edge cases ----------
def test_single_letter():
    for f in RUNGS:
        assert f("z") == [["z"]], f.__name__


def test_all_different():
    for f in RUNGS:
        assert f("abcd") == [["a", "b", "c", "d"]], f.__name__


@pytest.mark.parametrize("n", [1, 2, 5, 16])
def test_all_same_gives_every_cut_pattern(n):
    for f in RUNGS:
        assert len(f("a" * n)) == 2 ** (n - 1), f.__name__


def test_max_length_all_different():
    s = "abcdefghijklmnop"
    for f in RUNGS:
        assert f(s) == [list(s)], f.__name__


# ---------- what the cards claim ----------
def test_walk_trace():
    events = walk_trace("level")
    want = [
        ("place", ("l",)), ("place", ("l", "e")), ("place", ("l", "e", "v")),
        ("place", ("l", "e", "v", "e")), ("place", ("l", "e", "v", "e", "l")),
        ("found", ("l", "e", "v", "e", "l")), ("undo", ("l", "e", "v", "e", "l")),
        ("undo", ("l", "e", "v", "e")), ("reject", ("l", "e", "v", "el")),
        ("undo", ("l", "e", "v")), ("reject", ("l", "e", "ve")), ("reject", ("l", "e", "vel")),
        ("undo", ("l", "e")), ("reject", ("l", "ev")), ("place", ("l", "eve")),
        ("place", ("l", "eve", "l")), ("found", ("l", "eve", "l")), ("undo", ("l", "eve", "l")),
        ("undo", ("l", "eve")), ("reject", ("l", "evel")), ("undo", ("l",)),
        ("reject", ("le",)), ("reject", ("lev",)), ("reject", ("leve",)),
        ("place", ("level",)), ("found", ("level",)), ("undo", ("level",)),
    ]
    assert events == want
    assert sum(k in ("place", "reject") for k, _ in events) == 16


def test_first_pieces_card():
    assert first_pieces("level") == {"l": 8, "le": 4, "lev": 2, "leve": 1, "level": 1}
    assert sum(first_pieces("level").values()) == 16
    bad = [p for p in first_pieces("level") if p != p[::-1]]
    assert bad == ["le", "lev", "leve"]
    assert sum(first_pieces("level")[p] for p in bad) == 7


def test_level_counts():
    assert work("level") == dict(patterns=16, looked=32, calls=9, tests=16, stretches=15, answers=3)


def test_big_example_counts():
    assert len(MIXED) == 16
    assert work(MIXED) == dict(patterns=32768, looked=70228, calls=230, tests=648,
                               stretches=136, answers=60)


def test_short_loop_bug_loses_every_answer():
    for s in ["a", "aab", "level", "aaaa"]:
        assert partition_short_loop(s) == []


def test_table_order():
    order = table_order("level")
    assert len(order) == 15
    yes = [("level"[i:j + 1]) for _, i, j, ok in order if ok]
    assert yes == ["l", "e", "v", "e", "l", "eve", "level"]


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(131)
    for _ in range(3000):
        n = rng.randint(1, 10)
        alphabet = "abc"[:rng.randint(1, 3)]
        s = "".join(rng.choice(alphabet) for _ in range(n))
        want = norm(brute(s))
        for f in RUNGS:
            assert norm(f(s)) == want, (f.__name__, s)


def test_every_kept_piece_leads_to_an_answer():
    """The 'no dead ends' card: each prefix of good pieces is part of some answer."""
    rng = random.Random(7)
    for _ in range(1000):
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 10)))
        ways = partition(s)
        for kind, path in walk_trace(s):
            if kind == "place":
                assert any(tuple(w[:len(path)]) == path for w in ways), (s, path)

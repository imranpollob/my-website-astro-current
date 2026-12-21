import random

import pytest

from solution import (CALLS, LETTERS, RUNGS, Trie, TrieList, TrieSets, count_nodes, ends, insert_trace,
                      list_cost, list_scan, prefixes, run, sets_cost, starts_of, trie_cost, walk_trace)


def brute(calls):
    """Independent check: keep a plain list and compare with slicing."""
    words, out = [], []
    for name, arg in calls:
        if name == "insert":
            words.append(arg)
        elif name == "search":
            out.append(any(w == arg for w in words))
        else:
            out.append(any(w[:len(arg)] == arg for w in words))
    return out


# ---------- the official example (apple and app) ----------
OFFICIAL = [("insert", "apple"), ("search", "apple"), ("search", "app"), ("startsWith", "app"),
            ("insert", "app"), ("search", "app")]


@pytest.mark.parametrize("cls", RUNGS)
def test_official(cls):
    assert run(cls, OFFICIAL) == [True, False, True, True]


# ---------- our example (cover, problem cards) ----------
OURS = [("insert", "seat"), ("search", "sea"), ("startsWith", "sea"),
        ("insert", "sea"), ("search", "sea"), ("search", "seats"), ("startsWith", "sit")]
OURS_ANSWERS = [False, True, True, False, False]


@pytest.mark.parametrize("cls", RUNGS)
def test_our_example(cls):
    assert run(cls, OURS) == OURS_ANSWERS
    assert brute(OURS) == OURS_ANSWERS


# ---------- the walk cards ----------
WORDS = ["seat", "sell", "sea", "tea"]


def build():
    t = Trie()
    for w in WORDS:
        t.insert(w)
    return t


def test_insert_trace():
    t = Trie()
    got = [insert_trace(t, w) for w in WORDS]
    assert got[0] == ([("s", "new"), ("se", "new"), ("sea", "new"), ("seat", "new")], False)
    assert got[1] == ([("s", "reuse"), ("se", "reuse"), ("sel", "new"), ("sell", "new")], False)
    assert got[2] == ([("s", "reuse"), ("se", "reuse"), ("sea", "reuse")], False)   # only a mark
    assert got[3] == ([("t", "new"), ("te", "new"), ("tea", "new")], False)
    assert [sum(1 for _, k in s if k == "new") for s, _ in got] == [4, 2, 0, 3]
    assert count_nodes(t) == 9
    assert sum(len(w) for w in WORDS) == 14       # letters stored by a list: 14, nodes: 9


def test_tree_shape():
    t = build()
    assert prefixes(t) == ["", "s", "se", "sea", "seat", "sel", "sell", "t", "te", "tea"]
    assert ends(t) == ["sea", "seat", "sell", "tea"]


def test_mark_card():
    t = Trie()
    t.insert("seat")
    assert walk_trace(t, "se") == (["", "s", "se"], "no mark")
    assert t.search("se") is False and t.startsWith("se") is True


def test_query_walks():
    t = build()
    assert walk_trace(t, "sea") == (["", "s", "se", "sea"], "marked")
    assert walk_trace(t, "seats") == (["", "s", "se", "sea", "seat"], "missing")
    assert walk_trace(t, "tex") == (["", "t", "te"], "missing")
    assert t.search("sea") and not t.search("seats") and not t.startsWith("tex")


def test_list_scan_cards():
    # starts with ten checks every word of the list and none begins that way
    assert list_scan(["seat", "sell", "sea", "tea"], "ten") == [
        ("seat", False), ("sell", False), ("sea", False), ("tea", False)]
    # a hit stops the scan early
    assert list_scan(["seat", "sell", "sea", "tea"], "se") == [("seat", True)]


def test_sets_card():
    s = TrieSets()
    s.insert("seat")
    assert s.words == {"seat"} and s.starts == {"s", "se", "sea", "seat"}
    s.insert("sea")
    assert s.words == {"seat", "sea"} and s.starts == {"s", "se", "sea", "seat"}   # nothing new in the starts


# ---------- edge cases ----------
@pytest.mark.parametrize("cls", RUNGS)
def test_edges(cls):
    o = cls()
    assert o.startsWith("a") is False and o.search("a") is False       # empty store
    o.insert("a")
    assert o.search("a") and o.startsWith("a") and not o.search("aa") and not o.startsWith("aa")
    o.insert("a")                                                        # duplicate insert
    assert o.search("a")
    o.insert("abc")
    assert o.search("a") and o.search("abc") and not o.search("ab") and o.startsWith("ab")
    assert not o.startsWith("b") and not o.search("abcd") and not o.startsWith("abcd")


def test_duplicate_insert_adds_no_nodes():
    t = Trie()
    t.insert("seat")
    n = count_nodes(t)
    t.insert("seat")
    t.insert("sea")                                                      # a word that is a start: only a mark
    assert count_nodes(t) == n and t.search("sea")


@pytest.mark.parametrize("cls", RUNGS)
def test_longest_word_no_recursion(cls):
    w = "z" * LETTERS                                                    # 2000 letters: a loop, not recursion
    o = cls()
    o.insert(w)
    assert o.search(w) and o.startsWith(w[:1999]) and not o.search(w[:1999]) and not o.startsWith(w + "z")


# ---------- random: every rung against the brute force, over a tiny alphabet so hits happen ----------
def random_calls(rng, n):
    calls = []
    for _ in range(n):
        name = rng.choice(["insert", "search", "startsWith"])
        arg = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        calls.append((name, arg))
    return calls


def test_random():
    rng = random.Random(208)
    hits = 0
    for _ in range(1500):
        calls = random_calls(rng, rng.randint(1, 30))
        want = brute(calls)
        hits += sum(want)
        for cls in RUNGS:
            assert run(cls, calls) == want, (cls.__name__, calls)
    assert hits > 2000                                                   # many true answers: not a vacuous test


def test_random_wider_alphabet():
    rng = random.Random(7)
    for _ in range(300):
        calls = []
        for _ in range(rng.randint(1, 25)):
            name = rng.choice(["insert", "insert", "search", "startsWith"])
            calls.append((name, "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(1, 3)))))
        want = brute(calls)
        for cls in RUNGS:
            assert run(cls, calls) == want


# ---------- the numbers on the cost cards ----------
def test_costs():
    checks, letters = list_cost()
    assert checks == 225_000_000 and letters == 450_000_000_000
    # best split of 30,000 calls into inserts then scans is 15,000 and 15,000
    assert max(i * (CALLS - i) for i in range(0, CALLS + 1, 500)) == checks
    per_word, total = sets_cost()
    assert per_word == 2_001_000 and total == 60_030_000_000
    assert sum(len(s) for s in starts_of("a" * 6)) == 21                  # 1+2+3+4+5+6
    assert trie_cost() == 60_000_000


def test_cost_counts_match_small_cases():
    # the sets copy L(L+1)/2 letters per word, counted directly
    for L in (1, 2, 5, 40):
        assert sum(len(s) for s in starts_of("a" * L)) == L * (L + 1) // 2
    # the list scan checks every word when nothing matches
    for n in (1, 7, 30):
        words = [f"w{i}" for i in range(n)]
        assert len(list_scan(words, "zz")) == n


def test_watch_out_bug():
    from solution import TrieBuggy
    b, t = TrieBuggy(), Trie()
    for o in (b, t):
        o.insert("seat")
    assert b.search("sea") is True            # wrong: only seat was added
    assert t.search("sea") is False
    assert b.search("seat") is True and b.search("seats") is False

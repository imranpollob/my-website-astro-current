import os
import random
import re
import sys

import pytest

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (ALPHABET, DOTS, LETTERS, RUNGS, STORED, WordDictionary, WordList, count_nodes, ends,  # noqa: E402
                      fits, insert_trace, list_letter_checks, list_worst, run, scan_trace, starts, trie_bound,
                      trie_calls, trie_worst, walk_trace)

WORDS = ["map", "mop", "tap", "tip"]


def oracle(words, pattern):
    return any(re.fullmatch(pattern, w) for w in words)


def build(cls, words):
    obj = cls()
    for w in words:
        obj.addWord(w)
    return obj


@pytest.mark.parametrize("cls", RUNGS)
def test_official_example(cls):
    calls = [("addWord", "bad"), ("addWord", "dad"), ("addWord", "mad"), ("search", "pad"), ("search", "bad"),
             ("search", ".ad"), ("search", "b..")]
    assert run(cls, calls) == [False, True, True, True]


@pytest.mark.parametrize("cls", RUNGS)
def test_our_example(cls):
    obj = build(cls, WORDS)
    assert [obj.search(p) for p in ["tap", "top", ".ip", "m.p", ".ot", "..t", "t.", "ta", "t..", "..."]] == [
        True, False, True, True, False, False, False, False, True, True]


@pytest.mark.parametrize("cls", RUNGS)
def test_edge_cases(cls):
    empty = cls()
    assert empty.search("a") is False and empty.search(".") is False   # search before any add
    obj = build(cls, ["a", "ab", "ab"])                                # duplicates are harmless
    assert obj.search("a") and obj.search("ab") and obj.search(".") and obj.search("..") and obj.search("a.")
    assert not obj.search("...") and not obj.search("b") and not obj.search(".c")
    assert not obj.search("abc")                                       # longer than any word
    assert obj.search("." * 2) and not obj.search("." * 3)              # a dot is exactly one letter
    big = build(cls, ["z" * 25])
    assert big.search("." * 25) and big.search("z" * 24 + ".") and big.search(".z" + "." * 23) and not big.search("z" * 24)
    assert not big.search("." * 26)
    obj = build(cls, ["tap", "tip"])
    assert not obj.search("t.") and not obj.search("ta") and obj.search("t.p")   # a path is not a word


def test_random_against_regex():
    rng = random.Random(211)
    for _ in range(3000):
        alpha = "abc"[: rng.randint(1, 3)]
        words = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(0, 8))]
        pat = ["".join(rng.choice(alpha + "..") for _ in range(rng.randint(1, 6)))]
        pat += ["".join(rng.choice(alpha) for _ in range(rng.randint(1, 5)))]
        objs = [build(c, words) for c in RUNGS]
        for p in pat:
            want = oracle(words, p)
            for o in objs:
                assert o.search(p) is want, (type(o).__name__, words, p)


def test_random_interleaved_calls():
    rng = random.Random(7)
    for _ in range(400):
        objs, stored = [c() for c in RUNGS], []
        for _ in range(30):
            if rng.random() < 0.5:
                w = "".join(rng.choice("xyz") for _ in range(rng.randint(1, 4)))
                stored.append(w)
                for o in objs:
                    o.addWord(w)
            else:
                p = "".join(rng.choice("xyz.") for _ in range(rng.randint(1, 4)))
                for o in objs:
                    assert o.search(p) is oracle(stored, p)


def test_fits():
    assert fits("tip", ".ip") and fits("tip", "t..") and fits("tip", "...") and fits("tip", "tip")
    assert not fits("tip", "..") and not fits("tip", "....") and not fits("tip", "tap") and not fits("tip", ".a.")


# ---------- the exact traces the walks show ----------
def test_tree_of_the_walks():
    t = WordDictionary()
    traces = [insert_trace(t, w) for w in WORDS]
    assert [sum(1 for _, k in s if k == "new") for s in traces] == [3, 2, 3, 2]
    assert starts(t) == ["", "m", "ma", "map", "mo", "mop", "t", "ta", "tap", "ti", "tip"]
    assert ends(t) == ["map", "mop", "tap", "tip"] and count_nodes(t) == 10
    assert sum(len(w) for w in WORDS) == 12
    assert traces[1] == [("m", "reuse"), ("mo", "new"), ("mop", "new")]
    assert traces[3] == [("t", "reuse"), ("ti", "new"), ("tip", "new")]


def test_list_scan_card():
    scan = scan_trace(WORDS, ".ip")
    assert scan == [("map", [(0, "m", ".", True), (1, "a", "i", False)], False),
                    ("mop", [(0, "m", ".", True), (1, "o", "i", False)], False),
                    ("tap", [(0, "t", ".", True), (1, "a", "i", False)], False),
                    ("tip", [(0, "t", ".", True), (1, "i", "i", True), (2, "p", "p", True)], True)]
    assert sum(len(c) for _, c, _ in scan) == 9
    assert [w for w, _, _ in scan_trace(WORDS, "..t")] == WORDS and not any(ok for _, _, ok in scan_trace(WORDS, "..t"))


def test_walk_one_dot():
    t = build(WordDictionary, WORDS)
    ev, ans = walk_trace(t, ".ip")
    assert ans is True
    assert ev == [("enter", "", 0), ("enter", "m", 1), ("dead", "m", 1), ("enter", "t", 1), ("enter", "ti", 2),
                  ("enter", "tip", 3), ("found", "tip", 3)]


def test_walk_two_dots_miss():
    t = build(WordDictionary, WORDS)
    ev, ans = walk_trace(t, "..t")
    assert ans is False
    assert ev == [("enter", "", 0), ("enter", "m", 1), ("enter", "ma", 2), ("dead", "ma", 2), ("enter", "mo", 2),
                  ("dead", "mo", 2), ("enter", "t", 1), ("enter", "ta", 2), ("dead", "ta", 2), ("enter", "ti", 2),
                  ("dead", "ti", 2)]
    assert trie_calls(t, "..t") == 7   # the top, m, ma, mo, t, ta, ti


def test_walk_watch_out():
    t = build(WordDictionary, WORDS)
    ev, ans = walk_trace(t, "t.")
    assert ans is False
    assert ev == [("enter", "", 0), ("enter", "t", 1), ("enter", "ta", 2), ("nomark", "ta", 2), ("enter", "ti", 2),
                  ("nomark", "ti", 2)]
    ev, ans = walk_trace(t, "ta")
    assert ans is False and ev[-1] == ("nomark", "ta", 2)


def test_why_it_works_counts():
    t = build(WordDictionary, WORDS)
    root_kids = list(t.root.children)
    assert root_kids == ["m", "t"] and len(root_kids) < ALPHABET   # only two of the twenty six letters exist
    for c in "abcdefghijklmnopqrstuvwxyz":
        assert t.search(c + "ip") is (c == "t")


# ---------- the costs on the cards ----------
def test_costs():
    assert (STORED, LETTERS, DOTS, ALPHABET) == (5000, 25, 2, 26)
    assert list_worst() == 125_000 and STORED * LETTERS == 125_000
    assert trie_bound() == 16_251
    worst = trie_worst()
    assert worst == 15_575 and worst <= trie_bound()
    t = WordDictionary()
    for w in ["a" * 24 + "b", "c" * 25]:
        t.addWord(w)
    assert trie_calls(t, "a" * 25) == 25   # no dots: one call per letter, at most 26 with the last
    assert list_letter_checks(["abc", "abd"], "ab.") == 6

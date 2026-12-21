import math
import random
import sys
from itertools import permutations
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from solution import (alien_order, alien_order_brute, brute_trace, in_order, kahn_trace,  # noqa: E402
                      letters_of, pair_trace, read_rules, topo_order)

RUNGS = [alien_order_brute, alien_order]
EXAMPLE = ["stet", "to", "tore", "toe", "ore", "rot", "roe"]


def any_valid(words):
    """Independent check: does any order of the letters keep the words sorted?"""
    letters = sorted(set("".join(words)))
    return any(in_order(words, p) for p in permutations(letters))


def check(words, got):
    """A non-empty answer must hold every letter once and keep the words sorted."""
    if got == "":
        assert not any_valid(words), (words, got)
    else:
        assert sorted(got) == sorted(set("".join(words))), (words, got)
        assert in_order(words, got), (words, got)


# ---------- official examples (NeetCode's free version; LeetCode's text is premium) ----------
@pytest.mark.parametrize("words, want", [(["z", "o"], "zo"),
                                         (["hrn", "hrf", "er", "enn", "rfnn"], "hernf"),
                                         (["abc", "ab"], "")])
def test_official(words, want):
    for f in RUNGS:
        assert f(words) == want, f.__name__


def test_leetcode_classic():
    # the well-known LeetCode example: the only valid order is wertf
    for f in RUNGS:
        assert f(["wrt", "wrf", "er", "ett", "rftt"]) == "wertf"


# ---------- our example ----------
def test_main_example():
    for f in RUNGS:
        assert f(EXAMPLE) == "store"
    # the order is the only one that works
    assert [("".join(p)) for p in permutations("eorst") if in_order(EXAMPLE, p)] == ["store"]


def test_pair_trace():
    assert pair_trace(EXAMPLE) == [(0, "rule", 0, "s", "t"), (1, "prefix", 2, None, None),
                                   (2, "rule", 2, "r", "e"), (3, "rule", 0, "t", "o"),
                                   (4, "rule", 0, "o", "r"), (5, "rule", 2, "t", "e")]


def test_rules_and_counts():
    after, need = read_rules(EXAMPLE)
    assert after == {"s": ["t"], "t": ["o", "e"], "e": [], "o": ["r"], "r": ["e"]}
    assert need == {"s": 0, "t": 1, "e": 2, "o": 1, "r": 1}
    assert letters_of(EXAMPLE) == ["s", "t", "e", "o", "r"]


def test_kahn_trace():
    ev = kahn_trace(*read_rules(EXAMPLE))
    assert ev == [("start", {"s": 0, "t": 1, "e": 2, "o": 1, "r": 1}, ["s"]),
                  ("take", "s", [("t", 0, True)], ["t"]),
                  ("take", "t", [("o", 0, True), ("e", 1, False)], ["o"]),
                  ("take", "o", [("r", 0, True)], ["r"]),
                  ("take", "r", [("e", 0, True)], ["e"]),
                  ("take", "e", [], [])]


def test_brute_trace():
    bt = brute_trace(EXAMPLE)
    assert len(bt) == 94 and bt[-1] == ("store", None)
    assert all(b is not None for _, b in bt[:-1])
    assert bt[0] == ("eorst", 2)          # alphabetical first: tore before toe breaks
    assert math.factorial(5) == 120 and math.factorial(26) == 403291461126605635584000000


def test_only_first_difference():
    # ore before rot: o before r. Position two (e against t) must give no rule.
    assert pair_trace(["ore", "rot"]) == [(0, "rule", 0, "o", "r")]
    # stet before tore: the later e against r would wrongly suggest e before r
    assert pair_trace(["stet", "tore"]) == [(0, "rule", 0, "s", "t")]
    assert "store".index("r") < "store".index("e")


# ---------- edge cases ----------
def test_bad_prefix():
    for f in RUNGS:
        assert f(["tore", "to"]) == ""
    assert read_rules(["tore", "to"]) is None
    assert pair_trace(["tore", "to"]) == [(0, "bad", 2, None, None)]


def test_good_prefix_gives_no_rule():
    for f in RUNGS:
        check(["to", "toe"], f(["to", "toe"]))
    assert alien_order(["to", "toe"]) == "toe"
    after, need = read_rules(["to", "toe"])
    assert all(v == [] for v in after.values()) and set(need.values()) == {0}


def test_cycle():
    ws = ["toe", "ore", "rot", "tee"]
    for f in RUNGS:
        assert f(ws) == ""
    after, need = read_rules(ws)
    assert need == {"t": 1, "o": 1, "e": 0, "r": 1}
    assert topo_order(after, dict(need)) == ["e"]
    assert kahn_trace(after, need) == [("start", {"t": 1, "o": 1, "e": 0, "r": 1}, ["e"]),
                                       ("take", "e", [], [])]


def test_repeat_cycle():
    for f in RUNGS:
        assert f(["z", "x", "z"]) == ""


def test_letter_in_no_rule():
    # o and the second t appear in no rule, but every letter must be in the answer
    ws = ["toe", "toss"]
    assert pair_trace(ws) == [(0, "rule", 2, "e", "s")]
    for f in RUNGS:
        check(ws, f(ws))
        assert len(f(ws)) == 4


def test_single_and_same_words():
    for ws in (["rose"], ["ore", "ore"], ["s"], ["to", "to", "toe"]):
        for f in RUNGS:
            check(ws, f(ws))
    assert alien_order(["rose"]) == "rose"


def test_duplicate_rule():
    ws = ["ot", "oe", "rt", "re"]       # t before e twice, o before r once
    for f in RUNGS:
        check(ws, f(ws))
    after, need = read_rules(ws)
    assert after["t"] == ["e", "e"] and need["e"] == 2
    assert alien_order(ws) != ""


def test_limits():
    # 100 words of 100 letters: at most 99 neighbour pairs, at most 26 letters
    rng = random.Random(7)
    order = "".join(rng.sample("abcdefghijklmnopqrstuvwxyz", 26))
    rank = {c: i for i, c in enumerate(order)}
    words = sorted(("".join(rng.choice(order) for _ in range(100)) for _ in range(100)),
                   key=lambda w: [rank[c] for c in w])
    got = alien_order(words)
    assert got != "" and in_order(words, got) and sorted(got) == sorted(set("".join(words)))
    assert len(pair_trace(words)) == 99


# ---------- random cases against the brute force ----------
def random_case(rng):
    k = rng.randint(1, 5)
    alpha = rng.sample("abcdefghijklmnopqrstuvwxyz", k)
    hidden = alpha[:]
    rng.shuffle(hidden)
    rank = {c: i for i, c in enumerate(hidden)}
    words = ["".join(rng.choice(alpha) for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 7))]
    if rng.random() < 0.3 and words:
        w = rng.choice(words)
        words.append(w[:rng.randint(1, len(w))])          # a prefix, maybe of itself
    if rng.random() < 0.2 and words:
        words.append(rng.choice(words))                     # a repeat
    if rng.random() < 0.6:
        words.sort(key=lambda w: [rank[c] for c in w])     # valid under the hidden order
        if rng.random() < 0.15 and len(words) > 1:          # then break it a little
            i = rng.randrange(len(words) - 1)
            words[i], words[i + 1] = words[i + 1], words[i]
    return words


def test_random_against_brute():
    rng = random.Random(269)
    valid = invalid = 0
    for _ in range(3000):
        ws = random_case(rng)
        b = alien_order_brute(ws)
        f = alien_order(ws)
        check(ws, b)
        check(ws, f)
        assert (b == "") == (f == ""), ws
        if f:
            valid += 1
        else:
            invalid += 1
    assert valid > 1000 and invalid > 300, (valid, invalid)

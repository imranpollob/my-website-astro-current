import itertools
import math
import random
from functools import lru_cache

import pytest

from solution import (calls, generate_parenthesis, generate_parenthesis_brute,
                      generate_parenthesis_wrong_rule, is_valid, trace)

RUNGS = [generate_parenthesis_brute, generate_parenthesis]
ALL_N = range(1, 9)


def cancels(string):
    """Independent validity check: keep deleting touching pairs until nothing changes."""
    while "()" in string:
        string = string.replace("()", "")
    return string == ""


def by_pairs(n):
    """Independent generator: every valid string is (A)B for smaller valid A and B."""
    @lru_cache(maxsize=None)
    def build(k):
        if k == 0:
            return ("",)
        return tuple("(" + a + ")" + b for i in range(k) for a in build(i) for b in build(k - 1 - i))
    return sorted(build(n))


brute = lru_cache(maxsize=None)(lambda n: sorted(generate_parenthesis_brute(n)))


# ---------- official examples ----------
@pytest.mark.parametrize("n, want", [
    (3, ["((()))", "(()())", "(())()", "()(())", "()()()"]),
    (1, ["()"]),
])
def test_official(n, want):
    for f in RUNGS:
        assert sorted(f(n)) == want, f.__name__


# ---------- our examples ----------
def test_two_pairs():
    for f in RUNGS:
        assert sorted(f(2)) == ["(())", "()()"], f.__name__


def test_four_pairs():
    for f in RUNGS:
        assert len(f(4)) == 14, f.__name__


def test_order_of_the_walk():
    assert generate_parenthesis(3) == ["((()))", "(()())", "(())()", "()(())", "()()()"]


# ---------- every legal input ----------
@pytest.mark.parametrize("n", ALL_N)
def test_every_n(n):
    got = generate_parenthesis(n)
    assert sorted(got) == brute(n) == by_pairs(n)
    assert len(got) == len(set(got)) == math.comb(2 * n, n) // (n + 1)
    assert all(len(s) == 2 * n and s.count("(") == n and cancels(s) for s in got)


def test_answer_counts_on_the_rules_card():
    assert [len(generate_parenthesis(n)) for n in ALL_N] == [1, 2, 5, 14, 42, 132, 429, 1430]


def test_random_inputs():
    """The input is a single number from 1 to 8, so the 1,000 draws repeat (results are cached)."""
    rng = random.Random(22)
    fast = lru_cache(maxsize=None)(lambda n: sorted(generate_parenthesis(n)))
    for _ in range(1000):
        n = rng.randint(1, 8)
        assert fast(n) == brute(n)


def test_validity_check_on_random_strings():
    rng = random.Random(8)
    seen = {True: 0, False: 0}
    for _ in range(3000):
        s = "".join(rng.choice("()") for _ in range(rng.randint(0, 12)))
        assert is_valid(s) == cancels(s), s
        seen[is_valid(s)] += 1
    assert seen[True] > 100 and seen[False] > 1000


# ---------- the numbers and traces the cards show ----------
def test_counter_examples():
    def counts(s):
        out, k = [], 0
        for b in s:
            k += 1 if b == "(" else -1
            out.append(k)
        return out
    assert counts("(())") == [1, 2, 1, 0] and is_valid("(())")
    assert counts("())(") == [1, 0, -1, 0] and not is_valid("())(")
    assert counts("(()(") == [1, 2, 1, 2] and not is_valid("(()(")


def test_brute_numbers():
    strings = ["".join(p) for p in itertools.product("()", repeat=6)]
    assert len(strings) == 64 and sum(map(is_valid, strings)) == 5
    assert sum(s[0] == ")" for s in strings) == 32
    assert 2 ** 16 == 65536 and len(generate_parenthesis(8)) == 1430
    assert sum(1 for s in itertools.product("()", repeat=4) if is_valid("".join(s))) == 2


def test_partial_strings():
    assert calls(3) == 22 and calls(8) == 6917


@pytest.mark.parametrize("n", ALL_N)
def test_no_dead_ends(n):
    """Every partial string the two rules allow can still be finished."""
    finished = generate_parenthesis(n)
    for kind, path, opened, closed in trace(n):
        if kind == "place":
            assert any(s.startswith(path) for s in finished), path
            assert closed <= opened <= n


def test_exact_walk_trace():
    steps = [(k, p) for k, p, _, _ in trace(3)]
    assert steps[:7] == [("place", "("), ("place", "(("), ("place", "((("), ("place", "((()"),
                         ("place", "((())"), ("place", "((()))"), ("found", "((()))")]
    second = steps.index(("found", "(()())"))
    assert steps[7:second + 1] == [
        ("undo", "((())"), ("undo", "((()"), ("undo", "((("), ("undo", "(("),
        ("place", "(()"), ("place", "(()("), ("place", "(()()"), ("place", "(()())"), ("found", "(()())")]
    third = steps.index(("found", "(())()"))
    assert steps[second + 1:third + 1] == [
        ("undo", "(()()"), ("undo", "(()("), ("undo", "(()"),
        ("place", "(())"), ("place", "(())("), ("place", "(())()"), ("found", "(())()")]
    fourth = steps.index(("found", "()(())"))
    assert steps[third + 1:fourth + 1] == [
        ("undo", "(())("), ("undo", "(())"), ("undo", "(()"), ("undo", "(("), ("undo", "("),
        ("place", "()"), ("place", "()("), ("place", "()(("), ("place", "()(()"), ("place", "()(())"),
        ("found", "()(())")]
    fifth = steps.index(("found", "()()()"))
    assert steps[fourth + 1:fifth + 1] == [
        ("undo", "()(()"), ("undo", "()(("), ("undo", "()("),
        ("place", "()()"), ("place", "()()("), ("place", "()()()"), ("found", "()()()")]


def test_wrong_rule():
    """The watch-out card: with three pairs the bug returns 20 strings, 15 of them wrong."""
    got = generate_parenthesis_wrong_rule(3)
    assert len(got) == len(set(got)) == 20
    assert sum(not is_valid(s) for s in got) == 15
    assert ")))(((" in got

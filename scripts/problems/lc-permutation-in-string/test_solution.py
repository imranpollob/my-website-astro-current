import os
import random
import sys
from itertools import permutations

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (  # noqa: E402
    LETTERS, balances, check_by_counts, check_by_sorting, check_inclusion, check_plain_dict_bug,
    counts_cost, sort_cost, stretches, trace, wrong_cost,
)

S1, S2 = "oot", "zottkoto"  # the short's example
RUNGS = [check_by_sorting, check_by_counts, check_inclusion]


def oracle(s1, s2):
    """The slowest, simplest check: try every order of s1. Used by the tests only."""
    return any("".join(p) in s2 for p in set(permutations(s1)))


def test_official_examples():
    for f in RUNGS + [oracle]:
        assert f("ab", "eidbaooo") is True
        assert f("ab", "eidboaoo") is False


def test_our_examples():
    for f in RUNGS + [oracle]:
        assert f(S1, S2) is True
        assert f(S1, "otbot") is False
    assert S2.index("oto") == 5 and len(S2) == 8
    assert S1 not in S2  # the hit is a reordering, not s1 itself
    assert sorted({"".join(p) for p in permutations(S1)}) == ["oot", "oto", "too"]
    # the false example: every stretch of three holds a b, and only one o
    assert stretches(S1, "otbot") == ["otb", "tbo", "bot"]
    assert all("b" in w and w.count("o") == 1 for w in stretches(S1, "otbot"))


def test_think_first():
    assert not check_inclusion(S1, "ott")
    assert sorted("ott") != sorted(S1) and set("ott") == set(S1)


def test_sorting_walk():
    assert stretches(S1, S2) == ["zot", "ott", "ttk", "tko", "kot", "oto"]
    assert ["".join(sorted(w)) for w in stretches(S1, S2)] == ["otz", "ott", "ktt", "kot", "kot", "oot"]
    assert ["".join(sorted(w)) == "".join(sorted(S1)) for w in stretches(S1, S2)] == [False] * 5 + [True]


def test_walk_trace():
    # letters in the order o, t, z, k
    assert trace(S1, S2, "otzk") == [
        ("zot", [-1, 0, 1, 0], 2),
        ("ott", [-1, 1, 0, 0], 2),
        ("ttk", [-2, 1, 0, 1], 3),
        ("tko", [-1, 0, 0, 1], 2),
        ("kot", [-1, 0, 0, 1], 2),
        ("oto", [0, 0, 0, 0], 0),
    ]
    # the four letters shown are the only ones that ever have a score
    for w in stretches(S1, S2):
        assert all(b == 0 for ch, b in zip(LETTERS, balances(S1, w, LETTERS)) if ch not in "otzk")


def test_watch_out_bug():
    # a letter left behind at zero makes two equal tallies look different
    assert check_plain_dict_bug(S1, S2) is False and check_inclusion(S1, S2) is True
    assert {"o": 2, "t": 1, "z": 0, "k": 0} != {"o": 2, "t": 1}
    have = {}
    for ch in S2[:3]:
        have[ch] = have.get(ch, 0) + 1
    for right in range(3, len(S2)):
        have[S2[right]] = have.get(S2[right], 0) + 1
        have[S2[right - 3]] -= 1
    assert have == {"z": 0, "o": 2, "t": 1, "k": 0}


def test_edge_cases():
    for f in RUNGS + [oracle]:
        assert f("abc", "ab") is False  # s1 longer than s2
        assert f("a", "a") is True
        assert f("a", "b") is False
        assert f("ab", "ba") is True  # equal lengths
        assert f("ab", "ab") is True
        assert f("ab", "bacccc") is True  # the very first stretch
        assert f("ab", "ccccba") is True  # the very last stretch
        assert f("aab", "abcabb") is False  # letters present, never side by side
        assert f("aab", "abab") is True
        assert f("aaa", "aabaa") is False


def test_random_against_oracle():
    rng = random.Random(567)
    true_cases = 0
    for _ in range(4000):
        alphabet = rng.choice(["ab", "abc", "abcz"])
        s1 = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 6)))
        s2 = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 14)))
        want = oracle(s1, s2)
        true_cases += want
        for f in RUNGS:
            assert f(s1, s2) is want, (f.__name__, s1, s2)
    assert 1000 < true_cases < 3000


def test_cost_numbers():
    n, m = 10_000, 5_000  # near the worst length for the sorting way
    letters, steps = sort_cost(n, m)
    assert letters == 25_005_000
    assert 300_000_000 < steps < 320_000_000
    assert counts_cost(n, m) == 150_026
    assert wrong_cost(n, m) == 20_000
    # the score version never makes more than two updates per letter of s2, whatever the length of s1
    assert all(wrong_cost(n, k) == 2 * n for k in (1, 10, 9_999, 10_000))


def test_large_input_runs_fast():
    s2 = "a" * 10_000
    for f in [check_by_counts, check_inclusion]:
        assert f("a" * 4_999 + "b", s2) is False
        assert f("a" * 5_000, s2) is True


def test_ten_letters_orders():
    from math import factorial
    assert factorial(10) == 3_628_800

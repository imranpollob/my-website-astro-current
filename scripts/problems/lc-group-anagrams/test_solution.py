import itertools
import math
import random
from collections import Counter

import pytest

from solution import (
    comparisons_worst,
    group_anagrams,
    group_anagrams_compare,
    group_anagrams_list_key,
    group_anagrams_sorted,
    trace_compare,
    trace_counts,
    trace_map,
)

RUNGS = [group_anagrams_compare, group_anagrams_sorted, group_anagrams]
OURS = ["tops", "cat", "pots", "act", "dog", "stop"]


def norm(groups):
    """Order inside a group and order of groups do not matter. Repeated words are kept, never merged."""
    return sorted(sorted(g) for g in groups)


def check(strs):
    """The oracle comes from the statement: an anagram has the same letters the same number of times.

    It uses letter counters only, not sorting and not the tags the rungs use.
    """
    want = None
    for f in RUNGS:
        got = f(list(strs))
        # every word comes back exactly once, with repeats kept
        assert sorted(w for g in got for w in g) == sorted(strs), (f.__name__, strs, got)
        assert all(len(g) > 0 for g in got)
        for g in got:  # inside a group, every pair is an anagram
            for a, b in itertools.combinations(g, 2):
                assert Counter(a) == Counter(b), (f.__name__, strs, got)
        for g, h in itertools.combinations(got, 2):  # across groups, no pair is
            assert Counter(g[0]) != Counter(h[0]), (f.__name__, strs, got)
        if want is None:
            want = norm(got)
        assert norm(got) == want, (f.__name__, strs, got)
    return want


def test_official_examples():
    assert check(["eat", "tea", "tan", "ate", "nat", "bat"]) == [["ate", "eat", "tea"], ["bat"], ["nat", "tan"]]
    assert check([""]) == [[""]]
    assert check(["a"]) == [["a"]]


def test_our_example():
    assert check(OURS) == [["act", "cat"], ["dog"], ["pots", "stop", "tops"]]
    for f in RUNGS:
        assert norm(f(OURS)) == [["act", "cat"], ["dog"], ["pots", "stop", "tops"]]


def test_edge_cases():
    assert check(["", ""]) == [["", ""]]                    # empty words are anagrams of each other
    assert check(["", "a", ""]) == [["", ""], ["a"]]
    assert check(["a", "a"]) == [["a", "a"]]                # a repeated word stays twice
    assert check(["ab", "ba", "ab"]) == [["ab", "ab", "ba"]]
    assert check(["aab", "abb"]) == [["aab"], ["abb"]]      # same set of letters, different counts
    assert check(["abc", "abcd"]) == [["abc"], ["abcd"]]    # one extra letter
    assert check(["cat", "cart"]) == [["cart"], ["cat"]]
    assert check(["z", "y"]) == [["y"], ["z"]]              # the last letters of the alphabet
    assert check(["az", "za"]) == [["az", "za"]]
    assert check(["abc", "bca", "cab", "acb"]) == [["abc", "acb", "bca", "cab"]]   # everything in one group
    assert check(["a", "b", "c", "d"]) == [["a"], ["b"], ["c"], ["d"]]             # everything alone


def test_hundred_letter_words():
    w = "".join(chr(97 + i % 26) for i in range(100))
    r = w[::-1]
    other = w[:-1] + ("z" if w[-1] != "z" else "y")
    assert len(w) == len(r) == len(other) == 100
    assert check([w, r, other]) == norm([[w, r], [other]])


def test_counts_do_not_collide():
    # eleven a's and one b against one a and eleven b's: a count tag joined as a string would clash
    x = "a" * 11 + "b"
    y = "a" + "b" * 11
    assert "".join(str(n) for n in [11, 1]) == "".join(str(n) for n in [1, 11])
    assert check([x, y]) == [[x], [y]]


def test_list_key_is_the_bug():
    with pytest.raises(TypeError, match="unhashable type: 'list'"):
        group_anagrams_list_key(OURS)
    with pytest.raises(TypeError):
        {[0] * 26: 1}
    assert {tuple([0] * 26): 1}


def test_compare_trace():
    events, groups = trace_compare(OURS)
    assert events == [
        ("tops", [], None),
        ("cat", [("tops", False)], None),
        ("pots", [("tops", True)], 0),
        ("act", [("tops", False), ("cat", True)], 1),
        ("dog", [("tops", False), ("cat", False)], None),
        ("stop", [("tops", True)], 0),
    ]
    assert sum(len(e[1]) for e in events) == 7
    assert groups == [["tops", "pots", "stop"], ["cat", "act"], ["dog"]]
    assert norm(groups) == norm(group_anagrams_compare(OURS))


def test_map_trace():
    events, groups = trace_map(OURS)
    assert [(w, k, s) for w, k, s, _ in events] == [
        ("tops", "opst", False),
        ("cat", "act", False),
        ("pots", "opst", True),
        ("act", "act", True),
        ("dog", "dgo", False),
        ("stop", "opst", True),
    ]
    assert events[2][3] == {"opst": ["tops", "pots"], "act": ["cat"]}
    assert events[-1][3] == {"opst": ["tops", "pots", "stop"], "act": ["cat", "act"], "dgo": ["dog"]}
    assert groups == [["tops", "pots", "stop"], ["cat", "act"], ["dog"]]
    # the sorted-letters tag of the shown words
    assert "".join(sorted("tops")) == "".join(sorted("pots")) == "".join(sorted("stop")) == "opst"
    assert "".join(sorted("cat")) == "".join(sorted("act")) == "act" and "".join(sorted("dog")) == "dgo"
    assert "".join(sorted("cart")) == "acrt" != "act"
    assert norm(groups) == norm(group_anagrams_sorted(OURS))


def test_counts_trace():
    ev = trace_counts("tops")
    assert [(c, i) for c, i, _ in ev] == [("t", 19), ("o", 14), ("p", 15), ("s", 18)]
    final = ev[-1][2]
    assert sum(final) == 4 and [i for i, n in enumerate(final) if n] == [14, 15, 18, 19]
    assert final == trace_counts("pots")[-1][2] == trace_counts("stop")[-1][2]
    assert final != trace_counts("cat")[-1][2]
    assert trace_counts("cat")[-1][2] == trace_counts("act")[-1][2]
    assert trace_counts("") == []


def test_cost_numbers():
    n, L = 10_000, 100
    assert comparisons_worst(n) == 49_995_000                     # about fifty million
    assert comparisons_worst(6) == 15
    sorted_steps = n * L * math.log2(L)
    assert 6_000_000 < sorted_steps < 7_000_000                   # about seven million
    assert n * L == 1_000_000                                     # about one million
    assert 26 < L                                                 # long words: counters beat sorting a little


def test_worst_case_comparisons_are_reached():
    # every word alone in its group: word k is compared with k groups, so the total is n choose 2
    words = ["a" * k for k in range(1, 40)]
    events, groups = trace_compare(words)
    assert len(groups) == len(words)
    assert sum(len(e[1]) for e in events) == comparisons_worst(len(words))


def random_case(rng):
    alpha = rng.choice(["ab", "abc", "abcd", "abcdefghijklmnopqrstuvwxyz"])
    n = rng.randint(1, 12)
    maxlen = rng.randint(0, 5)
    words = ["".join(rng.choice(alpha) for _ in range(rng.randint(0, maxlen))) for _ in range(n)]
    return words


def test_random_against_oracle():
    rng = random.Random(1)
    multi = repeats = empties = 0
    for _ in range(3000):
        strs = random_case(rng)
        want = check(strs)
        multi += any(len(g) > 1 for g in want)
        repeats += len(set(strs)) < len(strs)
        empties += "" in strs
    assert multi > 2000          # the small alphabets make groups with several words
    assert repeats > 300         # repeated words are well exercised
    assert empties > 300         # so are empty words


def test_random_traces_agree():
    rng = random.Random(2)
    for _ in range(1500):
        strs = random_case(rng)
        assert norm(trace_compare(strs)[1]) == norm(group_anagrams_compare(strs))
        assert norm(trace_map(strs)[1]) == norm(group_anagrams_sorted(strs))
        # the order of groups follows the first word of each, for the compare and the map alike
        assert trace_compare(strs)[1] == group_anagrams_compare(strs)
        assert trace_map(strs)[1] == group_anagrams_sorted(strs) == group_anagrams(strs)


def test_long_input():
    rng = random.Random(3)
    n = 10_000
    strs = ["".join(rng.choice("abc") for _ in range(rng.randint(0, 100))) for _ in range(n)]
    by_sorted = group_anagrams_sorted(strs)
    assert norm(group_anagrams(strs)) == norm(by_sorted)
    assert sorted(w for g in by_sorted for w in g) == sorted(strs)
    # the slow rung, on a slice
    part = strs[:600]
    assert norm(group_anagrams_compare(part)) == norm(group_anagrams_sorted(part))

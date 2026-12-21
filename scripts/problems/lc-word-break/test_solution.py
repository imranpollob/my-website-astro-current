import itertools
import random
import sys

import pytest

from solution import (count_calls_xs, greedy_path, memo_calls, plain_calls, table_trace, word_break,
                      word_break_greedy, word_break_memo, word_break_plain)

RUNGS = [word_break_plain, word_break_memo, word_break]
CARPET = ["carpet", "car", "pet", "pets"]


def brute(s, words):
    """Independent check: try every way to cut the gaps between letters."""
    ws = set(words)
    n = len(s)
    for mask in range(1 << (n - 1)):
        cuts = [0] + [i + 1 for i in range(n - 1) if mask >> i & 1] + [n]
        if all(s[a:b] in ws for a, b in zip(cuts, cuts[1:])):
            return True
    return False


# ---------- official examples ----------
@pytest.mark.parametrize("s, words, want", [
    ("leetcode", ["leet", "code"], True),
    ("applepenapple", ["apple", "pen"], True),
    ("catsandog", ["cats", "dog", "sand", "and", "cat"], False),
])
def test_official(s, words, want):
    for f in RUNGS:
        assert f(s, words) == want, f.__name__


# ---------- our examples ----------
def test_main_example():
    for f in RUNGS:
        assert f("carpets", CARPET) is True
    assert brute("carpets", CARPET)


def test_problem_cards():
    # card 2: carpets is car + pets
    assert "car" + "pets" == "carpets"
    # card 3: a word can repeat, and a stray letter breaks it
    for f in RUNGS:
        assert f("carcar", CARPET) is True
        assert f("carpetc", CARPET) is False
    assert brute("carcar", CARPET) and not brute("carpetc", CARPET)


def test_single_letter_and_empty_rest():
    for f in RUNGS:
        assert f("a", ["a"]) is True
        assert f("a", ["b"]) is False
        assert f("ab", ["a"]) is False
        assert f("aaaa", ["a"]) is True
        assert f("aaaaa", ["aa", "aaa"]) is True
        assert f("aaaaaaa", ["aaaa", "aaa"]) is True
        assert f("aaa", ["aaaa"]) is False  # word longer than the string


def test_greedy_card():
    # take the first word that fits and never go back: carpet matches first and leaves s
    assert word_break_greedy("carpets", CARPET) is False
    assert word_break("carpets", CARPET) is True
    # the path the watch-out card shows: carpet, then stuck at start six on the letter s
    assert greedy_path("carpets", CARPET) == (["carpet"], 6)
    assert greedy_path("carpets", ["car", "pets", "carpet"]) == (["car", "pets"], None)
    # with the order flipped greedy happens to work, so the bug is about order
    assert word_break_greedy("carpets", ["car", "pets", "carpet"]) is True


# ---------- the traces the cards show ----------
def test_table_walk_trace():
    can, steps = table_trace("carpets", CARPET)
    assert can == [True, False, False, True, False, False, False, True]
    assert [(i, v) for i, _, _, v in steps] == [(6, False), (5, False), (4, False), (3, True),
                                                (2, False), (1, False), (0, True)]
    by = {i: (r, w) for i, r, w, _ in steps}
    # only cells three and zero have a word that fits
    assert [i for i, (r, _) in by.items() if r] == [3, 0]
    assert by[3] == ([("pet", 6, False), ("pets", 7, True)], "pets")
    assert by[0] == ([("carpet", 6, False), ("car", 3, True)], "car")


def test_edge_case_trace():
    can, steps = table_trace("carpetc", CARPET)
    assert can == [False, False, False, False, False, False, False, True]
    by = {i: (r, w) for i, r, w, _ in steps}
    assert by[0] == ([("carpet", 6, False), ("car", 3, False)], None)
    assert by[3] == ([("pet", 6, False)], None)
    assert [i for i, (r, _) in by.items() if r] == [3, 0]
    assert word_break("carpetc", CARPET) is False


def test_plain_tree_trace():
    count, tree = plain_calls("carpets", CARPET)
    # five calls: 0, then carpet to 6 (fails), car to 3, pet to 6 (fails again), pets to 7 (works)
    assert tree == [(0, None, 0, True), (1, 0, 6, False), (2, 0, 3, True), (3, 2, 6, False), (4, 2, 7, True)]
    assert count == [1, 0, 0, 1, 0, 0, 2, 1]


def test_xs_cost_card():
    words = ["x", "xx"]
    s = "xxxxxz"
    count, _ = plain_calls(s, words)
    assert count == [1, 1, 2, 3, 5, 8, 0] and sum(count) == 20
    assert not word_break_plain(s, words)
    total, asked = count_calls_xs(5)
    assert (total, asked) == (20, [1, 1, 2, 3, 5, 8, 0])
    # the recurrence agrees with a real run for a bigger k
    for k in (8, 12, 15):
        want, _ = plain_calls("x" * k + "z", words)
        assert count_calls_xs(k)[0] == sum(want)
    assert count_calls_xs(30)[0] == 3_524_577
    assert count_calls_xs(40)[0] == 433_494_436
    assert count_calls_xs(300)[0] > 10**62


def test_memo_card():
    words = ["x", "xx"]
    count, hits = memo_calls("xxxxxz", words)
    assert count == [1, 1, 2, 2, 2, 2, 0] and sum(count) == 10
    assert hits == [0, 0, 1, 1, 1, 1, 0]
    # one answer per start: calls stay about two per start however long the string is
    assert sum(memo_calls("x" * 30 + "z", words)[0]) == 60
    assert sum(memo_calls("x" * 40 + "z", words)[0]) == 80
    assert word_break_memo("x" * 300 + "z", words) is False


def test_long_inputs_and_limits():
    words = ["x", "xx"]
    assert word_break("x" * 299 + "z", words) is False
    assert word_break("x" * 300, words) is True
    # 300 letters, 1000 unique words of up to 20 letters
    rng = random.Random(139)
    uniq = set()
    while len(uniq) < 1000:
        uniq.add("".join(rng.choice("ab") for _ in range(rng.randint(10, 20))))
    big = sorted(uniq)
    assert len(big) == 1000 and max(map(len, big)) <= 20
    pieces = "".join(rng.choice(big) for _ in range(15))
    assert len(pieces) <= 300
    for f in RUNGS[1:]:
        assert f(pieces, big) is True
    assert word_break(pieces + "c", big) is False  # 'c' is not in any word


def test_recursion_depth_ok_at_limit():
    # the plain and memo rungs call 300 deep at most, well inside Python's default limit
    assert sys.getrecursionlimit() >= 1000
    assert word_break_memo("x" * 300, ["x"]) is True
    assert word_break_plain("x" * 300, ["x"]) is True


def test_cost_numbers():
    assert 300 * 1000 == 300_000
    assert 300 * 1000 * 20 == 6_000_000


# ---------- random against brute force ----------
def test_random_against_brute():
    rng = random.Random(1390)
    yes = no = 0
    for _ in range(2000):
        alpha = "ab" if rng.random() < 0.5 else "abc"
        words = list({"".join(rng.choice(alpha) for _ in range(rng.randint(1, 4))) for _ in range(rng.randint(1, 5))})
        if rng.random() < 0.5:
            s = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 11)))
        else:  # built from the words, then maybe one letter changed
            s = "".join(rng.choice(words) for _ in range(rng.randint(1, 4)))[:11]
            if rng.random() < 0.5:
                k = rng.randrange(len(s))
                s = s[:k] + rng.choice(alpha) + s[k + 1:]
        want = brute(s, words)
        for f in RUNGS:
            assert f(s, words) == want, (f.__name__, s, words)
        yes += want
        no += not want
    assert yes > 600 and no > 600


def test_random_built_from_words_is_true():
    rng = random.Random(7)
    for _ in range(500):
        words = list({"".join(rng.choice("abc") for _ in range(rng.randint(1, 5))) for _ in range(rng.randint(1, 6))})
        s = "".join(rng.choice(words) for _ in range(rng.randint(1, 8)))
        for f in RUNGS:
            assert f(s, words) is True


def test_random_greedy_wrong_sometimes():
    rng = random.Random(11)
    wrong = 0
    for _ in range(3000):
        words = list({"".join(rng.choice("ab") for _ in range(rng.randint(2, 5))) for _ in range(rng.randint(2, 6))})
        s = "".join(rng.choice("ab") for _ in range(rng.randint(4, 12)))
        if word_break_greedy(s, words) != word_break(s, words):
            wrong += 1
            assert word_break_greedy(s, words) is False  # greedy only ever misses, never invents
    assert wrong > 20

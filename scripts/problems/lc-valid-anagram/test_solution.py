import random
from collections import Counter

from solution import (is_anagram, is_anagram_counter, is_anagram_crossoff, is_anagram_same_letters,
                      is_anagram_sorted, trace_counts, trace_crossoff)

RUNGS = [is_anagram_crossoff, is_anagram_sorted, is_anagram, is_anagram_counter]
OURS = ("spoons", "snoops")


def brute(s, t):
    # straight from the statement: t uses exactly the letters of s, each as often as in s
    return len(s) == len(t) and sorted(s) == sorted(t)


def check(s, t, want):
    for f in RUNGS:
        assert f(s, t) is want, (f.__name__, s, t)


def test_official_examples():
    check("anagram", "nagaram", True)
    check("rat", "car", False)


def test_our_examples():
    check("spoons", "snoops", True)
    check("spoons", "spoofs", False)
    check("tool", "toll", False)


def test_edge_cases():
    check("a", "a", True)
    check("a", "b", False)
    check("ab", "abc", False)           # different lengths
    check("abc", "ab", False)
    check("aab", "abb", False)          # same letters, different counts
    check("zz", "zz", True)             # the last slot
    check("az", "za", True)
    check("ab" * 600, "ba" * 600, True)         # a longer case for every rung
    for f in RUNGS[1:]:                         # the largest size, without the quadratic rung
        assert f("a" * 50000, "a" * 50000)
        assert not f("a" * 49999 + "b", "a" * 50000)
        assert f("ab" * 25000, "ba" * 25000)
    assert not is_anagram_crossoff("a" * 5000 + "b", "a" * 5001)


def test_unicode_follow_up():
    # the hash map version handles any characters; the 26 slot array is only for a to z
    assert is_anagram_counter("héllo", "olléh")
    assert not is_anagram_counter("héllo", "hello")


def test_same_letters_bug():
    assert is_anagram_same_letters("tool", "toll") is True     # the bug says yes
    assert is_anagram("tool", "toll") is False
    assert is_anagram_same_letters("spoons", "snoops") is True
    assert is_anagram_same_letters("aab", "abb") is True


def test_random_against_brute_force():
    rng = random.Random(242)
    yes = no = 0
    for _ in range(3000):
        n = rng.randint(1, 8)
        alpha = "abc" if rng.random() < 0.6 else "abcdefghijklmnopqrstuvwxyz"
        s = "".join(rng.choice(alpha) for _ in range(n))
        r = rng.random()
        if r < 0.5:
            t = list(s)
            rng.shuffle(t)
            t = "".join(t)
        elif r < 0.8:
            t = list(s)
            rng.shuffle(t)
            t[rng.randrange(n)] = rng.choice(alpha)
            t = "".join(t)
        else:
            t = "".join(rng.choice(alpha) for _ in range(rng.randint(1, 8)))
        want = brute(s, t)
        yes += want
        no += not want
        check(s, t, want)
    assert yes > 500 and no > 500


def test_walk_cross_off_trace():
    ev, ans = trace_crossoff(*OURS)
    assert ans is True
    # s p o o n s against s n o o p s: where each letter is found, and how many looks it takes
    assert [(f, l) for _, f, l in ev] == [(0, 1), (4, 5), (2, 3), (3, 4), (1, 2), (5, 6)]
    assert sum(l for _, _, l in ev) == 21
    ev2, ans2 = trace_crossoff("spoons", "spoofs")
    assert ans2 is False and ev2[-1][1] is None


def test_walk_count_trace():
    ev, ans = trace_counts(*OURS)
    assert ans is True
    ups = [e for e in ev if e[0] == "up"]
    downs = [e for e in ev if e[0] == "down"]
    assert [e[3] for e in ups] == [{"s": 1}, {"s": 1, "p": 1}, {"s": 1, "p": 1, "o": 1}, {"s": 1, "p": 1, "o": 2},
                                   {"s": 1, "p": 1, "o": 2, "n": 1}, {"s": 2, "p": 1, "o": 2, "n": 1}]
    assert [e[3] for e in downs] == [{"s": 1, "p": 1, "o": 2, "n": 1}, {"s": 1, "p": 1, "o": 2},
                                     {"s": 1, "p": 1, "o": 1}, {"s": 1, "p": 1}, {"s": 1}, {}]
    ev3, ans3 = trace_counts("tool", "toll")
    assert ans3 is False and ev3[-1][3] == {"o": 1, "l": -1}


def test_trace_matches_counter():
    rng = random.Random(7)
    for _ in range(500):
        s = "".join(rng.choice("abc") for _ in range(rng.randint(1, 7)))
        t = "".join(rng.choice("abc") for _ in range(rng.randint(1, 7)))
        ev, ans = trace_counts(s, t)
        assert ans == (Counter(s) == Counter(t))


def test_cross_off_cost_is_triangular_when_the_answer_is_yes():
    # each letter's looks are its found position plus one, and the found positions are all different
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(1, 30)
        s = "".join(rng.choice("abc") for _ in range(n))
        t = list(s)
        rng.shuffle(t)
        ev, ans = trace_crossoff(s, "".join(t))
        assert ans and sum(l for _, _, l in ev) == n * (n + 1) // 2

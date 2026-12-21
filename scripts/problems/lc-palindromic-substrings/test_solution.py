import random

from solution import (brute_comparisons, brute_trace, count_brute, count_substrings, count_table, expand_count,
                      expand_steps, expand_trace, is_palindrome, middle_counts, table_trace)

RUNGS = [count_brute, count_table, count_substrings]


def reference(s):
    # independent: slice and compare with the reverse
    return sum(1 for i in range(len(s)) for j in range(i + 1, len(s) + 1) if s[i:j] == s[i:j][::-1])


def check(s, want=None):
    ref = reference(s)
    if want is not None:
        assert ref == want, (s, ref, want)
    for f in RUNGS:
        assert f(s) == ref, (f.__name__, s, f(s), ref)


def test_official_examples():
    check("abc", 3)
    check("aaa", 6)


def test_our_examples():
    check("peeper", 9)
    check("zzzz", 10)
    check("racecar", 10)
    check("noon", 6)
    check("abab", 6)


def test_edge_cases():
    check("a", 1)
    check("ab", 2)
    check("aa", 3)
    check("abcd", 4)
    check("aaaa", 10)
    check("abba", 6)
    check("0", 1)
    # all equal: every stretch passes, n(n+1)/2
    for n in (1, 2, 5, 50, 300):
        check("q" * n, n * (n + 1) // 2)
    # all distinct: only single letters
    check("abcdefghijklmnopqrstuvwxyz", 26)
    # the largest allowed input
    assert count_substrings("a" * 1000) == 500_500
    assert count_table("a" * 100) == 5050


def test_is_palindrome():
    assert is_palindrome("") and is_palindrome("x") and is_palindrome("peep") and is_palindrome("epe")
    assert not is_palindrome("peepe") and not is_palindrome("ab")


def test_walk_peeper_stretches():
    # the "test every stretch" card: 21 stretches, 9 pass, in start-then-end order
    t = brute_trace("peeper")
    assert len(t) == 21
    assert [(i, j) for i, j, ok in t if ok] == [(0, 0), (0, 3), (1, 1), (1, 2), (2, 2), (2, 4), (3, 3), (4, 4), (5, 5)]


def test_walk_peeper_table():
    t = table_trace("peeper")
    yes = [(i, j) for i, j, ok in t if ok]
    assert yes == [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (1, 2), (2, 4), (0, 3)]
    by_size = {}
    for i, j, ok in t:
        by_size.setdefault(j - i + 1, []).append(ok)
    assert [sum(by_size[k]) for k in range(1, 7)] == [6, 1, 1, 1, 0, 0]
    # running count after each size: 6, 7, 8, 9, 9, 9
    assert [sum(sum(by_size[m]) for m in range(1, k + 1)) for k in range(1, 7)] == [6, 7, 8, 9, 9, 9]
    # eepe has matching ends but its inside, ep, is not a palindrome
    assert ("peeper"[1], "peeper"[4]) == ("e", "e") and not dict(((i, j), ok) for i, j, ok in t)[(2, 3)]
    assert not dict(((i, j), ok) for i, j, ok in t)[(1, 4)]


def test_walk_peeper_middles():
    # eleven middles for six letters; letter 0, gap 0-1, letter 1, ...
    assert middle_counts("peeper") == [1, 0, 1, 2, 1, 0, 2, 0, 1, 0, 1]
    assert sum(middle_counts("peeper")) == 9
    # the gap between the two es: ee, then peep, then it runs off the left edge
    assert expand_trace("peeper", 1, 2) == [(1, 2, True), (0, 3, True)]
    assert expand_count("peeper", 1, 2) == 2
    # the letter p at index 3: p, then epe, then e against r stops
    assert expand_trace("peeper", 3, 3) == [(3, 3, True), (2, 4, True), (1, 5, False)]
    assert expand_count("peeper", 3, 3) == 2


def test_walk_racecar_middle():
    # the "think first" peel: racecar -> aceca -> cec -> e
    s = "racecar"
    assert is_palindrome(s) and is_palindrome(s[1:-1]) and is_palindrome(s[2:-2]) and is_palindrome(s[3:-3])
    assert expand_trace(s, 3, 3) == [(3, 3, True), (2, 4, True), (1, 5, True), (0, 6, True)]


def test_watch_out_zzzz():
    # skipping the gaps loses the even palindromes
    letters_only = sum(expand_count("zzzz", i, i) for i in range(4))
    gaps_only = sum(expand_count("zzzz", i, i + 1) for i in range(4))
    assert (letters_only, gaps_only) == (6, 4)
    assert letters_only + gaps_only == 10


def test_cost_numbers():
    assert brute_comparisons(1000) == 83_458_250
    s = "a" * 1000
    # all equal: every pass of the loop is a match and runs off the edge, so passes = palindromes
    assert expand_steps(s) == 500_500
    # brute comparisons formula against a real count on a small input
    def counted(t):
        c = 0
        for i in range(len(t)):
            for j in range(i, len(t)):
                u = t[i:j + 1]
                l, r = 0, len(u) - 1
                while l < r:
                    c += 1
                    if u[l] != u[r]:
                        break
                    l, r = l + 1, r - 1
        return c
    for n in (1, 2, 3, 7, 20):
        assert counted("a" * n) == brute_comparisons(n)


def test_random_against_reference():
    rng = random.Random(647)
    for _ in range(1500):
        n = rng.randint(1, 14)
        alpha = rng.choice(["ab", "abc", "abcd", "a"])
        check("".join(rng.choice(alpha) for _ in range(n)))
    for _ in range(60):
        n = rng.randint(15, 45)
        alpha = rng.choice(["ab", "abc"])
        s = "".join(rng.choice(alpha) for _ in range(n))
        ref = reference(s)
        assert count_table(s) == ref and count_substrings(s) == ref and count_brute(s) == ref


def test_random_palindrome_heavy():
    # build strings from mirrored halves so long palindromes are common
    rng = random.Random(91)
    for _ in range(300):
        half = "".join(rng.choice("abc") for _ in range(rng.randint(1, 6)))
        s = half + (rng.choice("abc") if rng.random() < 0.5 else "") + half[::-1]
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 3))) + s
        check(s)

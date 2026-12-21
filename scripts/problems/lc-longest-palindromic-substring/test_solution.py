import random

from solution import (brute_comparisons, expand, is_palindrome, longest_palindrome, longest_palindrome_brute,
                      longest_palindrome_table, middle_reach, table_trace)

RUNGS = [longest_palindrome_brute, longest_palindrome_table, longest_palindrome]
ALNUM = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def reference(s):
    # independent: longest length over all substrings, leftmost start
    best, start = 0, 0
    for i in range(len(s)):
        for j in range(i + 1, len(s) + 1):
            t = s[i:j]
            if t == t[::-1] and len(t) > best:
                best, start = len(t), i
    return s[start:start + best]


def check(s, want=None):
    ref = reference(s)
    if want is not None:
        assert ref == want, (s, ref, want)
    for f in RUNGS:
        assert f(s) == ref, (f.__name__, s, f(s), ref)


def valid(s, out):
    # the official judge: any longest palindromic substring is accepted
    return out in s and out == out[::-1] and len(out) == len(reference(s))


def test_official_examples():
    # babad: bab and aba both accepted; cbbd: bb
    for f in RUNGS:
        assert valid("babad", f("babad"))
        assert f("cbbd") == "bb"
    assert reference("babad") == "bab"


def test_our_examples():
    check("cabbad", "abba")
    check("abaxcdc", "aba")      # tie with cdc: the leftmost wins
    check("xyz", "x")
    check("level", "level")
    check("noon", "noon")


def test_edge_cases():
    check("a", "a")
    check("ab", "a")
    check("aa", "aa")
    check("aaa", "aaa")
    check("abc", "a")
    check("aaaa", "aaaa")
    check("abba", "abba")
    check("abcba", "abcba")
    check("0", "0")
    check("Aa", "A")            # compared exactly: capital and small are different
    check("abcdedcbaxyz", "abcdedcba")
    check("xabbay", "abba")
    check("forgeeksskeegfor", "geeksskeeg")
    check("a" * 1000, "a" * 1000)


def test_is_palindrome():
    assert is_palindrome("") and is_palindrome("a") and is_palindrome("abba") and is_palindrome("abcba")
    assert not is_palindrome("ab") and not is_palindrome("cabb") and not is_palindrome("bbad")


def test_brute_walk_trace():
    # the figure's length four windows over cabbad
    s = "cabbad"
    assert [(s[i:i + 4], is_palindrome(s[i:i + 4])) for i in range(3)] == [("cabb", False), ("abba", True), ("bbad", False)]
    assert s[0] != s[3] and s[1] == s[4] and s[2] == s[3]   # cabb fails at once; abba needs two matches


def test_table_walk_trace():
    s = "cabbad"
    order = table_trace(s)
    assert len(order) == 21
    trues = [(i, j) for i, j, ok in order if ok]
    assert trues == [(0, 0), (1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (2, 3), (1, 4)]
    # the cell for abba reads the cell for bb, which is already true
    assert dict(((i, j), ok) for i, j, ok in order)[(2, 3)] is True
    assert [(i, j) for i, j, ok in order].index((2, 3)) < [(i, j) for i, j, ok in order].index((1, 4))
    # nothing of length three, five or six is a palindrome
    assert all(not ok for i, j, ok in order if j - i + 1 in (3, 5, 6))
    # abba is the longest true cell, and it is the answer
    assert max(((j - i + 1, i) for i, j, ok in order if ok), key=lambda v: (v[0], -v[1])) == (4, 1)


def test_middle_walk_trace():
    s = "cabbad"
    r = middle_reach(s)
    assert len(r) == 11
    # letters stay 1; gaps are 0 except the gap between the two b's, which grows to abba
    assert [size for _, size in r] == [1, 0, 1, 0, 1, 4, 1, 0, 1, 0, 1]
    assert r[5] == (1, 4)
    # steps for the b-b middle: b=b, a=a, then c against d stops it
    s2 = s
    left, right, steps = 2, 3, []
    while left >= 0 and right < len(s2):
        steps.append((s2[left], s2[right], s2[left] == s2[right]))
        if s2[left] != s2[right]:
            break
        left, right = left - 1, right + 1
    assert steps == [("b", "b", True), ("a", "a", True), ("c", "d", False)]


def test_watch_out_letters_only():
    # growing only from letters misses every even palindrome
    def letters_only(s):
        best = s[0]
        for i in range(len(s)):
            l = r = i
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l, r = l - 1, r + 1
            if r - l - 1 > len(best):
                best = s[l + 1:r]
        return best
    assert letters_only("cabbad") == "c"           # the figure: from letters alone
    assert letters_only("abcba") == "abcba"        # odd ones are fine
    assert longest_palindrome("cabbad") == "abba"


def test_cost_numbers():
    # simple count agrees with brute force counting on small all-equal strings
    for n in range(1, 30):
        count = 0
        for i in range(n):
            for j in range(i, n):
                count += (j - i + 1) // 2
        assert brute_comparisons(n) == count
    assert brute_comparisons(1000) == 83_458_250     # "about eighty three million" on the cost card
    assert 1000 * 1001 // 2 == 500_500                # cells of the table that are ever filled
    assert 1000 * 1000 == 1_000_000                   # cells the table holds
    # growth steps (matches) for a thousand equal letters: one per palindrome, the same 500,500
    assert sum((size + 1) // 2 for _, size in middle_reach("a" * 1000)) == 500_500
    assert len(middle_reach("a" * 1000)) == 1999      # one thousand letters and nine hundred ninety nine gaps


def test_random_against_reference():
    rng = random.Random(7)
    for _ in range(1500):
        n = rng.randint(1, 14)
        alpha = rng.choice(["ab", "abc", "ab1", ALNUM])
        s = "".join(rng.choice(alpha) for _ in range(n))
        check(s)
    # structured: build around a hidden palindrome
    for _ in range(300):
        core = "".join(rng.choice("abc") for _ in range(rng.randint(0, 5)))
        pal = core + rng.choice(["", "a", "b"]) + core[::-1]
        s = "".join(rng.choice("abc") for _ in range(rng.randint(0, 4))) + pal + "".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
        if s:
            check(s)


def test_random_larger_fast_rungs():
    rng = random.Random(11)
    for _ in range(200):
        n = rng.randint(30, 120)
        s = "".join(rng.choice("ab") for _ in range(n))
        ref = reference(s)
        assert longest_palindrome_table(s) == ref
        assert longest_palindrome(s) == ref
        assert valid(s, longest_palindrome(s))


def test_max_size_runs():
    s = "ab" * 500
    assert longest_palindrome(s) == longest_palindrome_table(s) == "ab" * 499 + "a"
    assert len(longest_palindrome("a" * 1000)) == 1000


def test_odd_example_trace():
    # the small odd case on the idea card: level, middle letter v grows to the whole word
    s = "level"
    assert expand(s, 2, 2) == (0, 5)
    steps, left, right = [], 2, 2
    while left >= 0 and right < len(s) and s[left] == s[right]:
        steps.append((s[left], s[right]))
        left, right = left - 1, right + 1
    assert steps == [("v", "v"), ("e", "e"), ("l", "l")]
    assert expand(s, 2, 3) == (3, 0)       # the gap between v and e finds nothing


def test_expand_edges():
    assert expand("ab", 1, 2) == (2, 0)    # right runs off the end
    assert expand("ab", 0, 0) == (0, 1)
    assert expand("aa", 0, 1) == (0, 2)


def test_early_stop_on_ordinary_strings():
    # on a string with no repeats, every middle stops at once: at most one step per middle
    s = "abcdefghij" * 100
    from solution import middle_reach
    assert all(size <= 1 for _, size in middle_reach(s))


def test_key_idea_card_level():
    # "level": ends l and l match, and the inside, eve, is already yes; eve reads v, which is yes
    order = [(i, j) for i, j, ok in table_trace("level")]
    yes = {(i, j) for i, j, ok in table_trace("level") if ok}
    assert {(2, 2), (1, 3), (0, 4)} <= yes
    assert order.index((2, 2)) < order.index((1, 3)) < order.index((0, 4))
    assert "level"[0] == "level"[4] and "level"[1] == "level"[3]


def test_ordinary_text_stops_almost_at_once():
    # the cost card says growing stops almost at once on ordinary text: random lowercase letters
    rng = random.Random(3)
    s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(1000))
    reach = middle_reach(s)
    outward = sum(size // 2 for _, size in reach)   # steps taken beyond the first pair, over all 1999 middles
    assert outward < 150                            # under one step in ten per middle; the worst case is 499,500
    assert sum(1 for _, size in reach if size > 3) <= 5

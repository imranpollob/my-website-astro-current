import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import changes, longest_brute, longest_fast, longest_window, trace_fast, trace_window  # noqa: E402

EX = "AABCBBABC"  # the short's example, k = 2
RUNGS = [longest_brute, longest_window, longest_fast]


def naive(s, k):
    """A separate, plainly written check: try every stretch and every letter to turn it into."""
    best = 0
    for i in range(len(s)):
        for j in range(i, len(s)):
            w = s[i:j + 1]
            if any(len(w) - w.count(c) <= k for c in set(w)):
                best = max(best, len(w))
    return best


def forgets_to_remove(s, k):
    """The bug on the Watch out card: the letter that leaves is never taken out of the counts."""
    counts, left, top = {}, 0, 0
    for right in range(len(s)):
        counts[s[right]] = counts.get(s[right], 0) + 1
        top = max(top, counts[s[right]])
        if (right - left + 1) - top > k:
            left += 1
    return len(s) - left


def test_official_examples():
    for f in RUNGS:
        assert f("ABAB", 2) == 4
        assert f("AABABBA", 1) == 4


def test_our_example():
    for f in RUNGS:
        assert f(EX, 2) == 6
    # the answer window is BCBBAB: six letters, four B, two changes
    assert changes(EX, 2, 7) == 2
    assert [(i, j) for i in range(9) for j in range(i, 9) if j - i + 1 == 6 and changes(EX, i, j) <= 2] == [(2, 7)]
    assert not any(j - i + 1 == 7 and changes(EX, i, j) <= 2 for i in range(9) for j in range(i, 9) if j < 9)


def test_problem_cards():
    s = "BBABCBB"
    assert [f(s, k) for f in RUNGS for k in (0, 1, 2)] == [2, 4, 7] * 3
    assert s.count("B") == 5  # the most common letter overall is B, but k = 1 reaches only 4
    # think first: AABACA keeps A (two changes); turning into B costs five
    w = "AABACA"
    assert [len(w) - w.count(c) for c in "ABC"] == [2, 5, 5]
    # quiz: eight letters, the commonest appears five times, so three changes
    assert 8 - 5 == 3
    # the rules: n squared over two stretches
    assert 100000 * 100001 // 2 == 5000050000 and 26 * 100000 == 2600000


def test_every_stretch_grid():
    grid = {(i, j): changes(EX, i, j) for i in range(9) for j in range(i, 9)}
    assert len(grid) == 45
    ok = [p for p, c in grid.items() if c <= 2]
    best = max(ok, key=lambda p: (p[1] - p[0], -p[0]))
    assert best == (2, 7) and len(ok) == 35 and len(grid) - len(ok) == 10
    # the overlap on the cost card: AABC and ABCB share three letters
    assert EX[0:4] == "AABC" and EX[1:5] == "ABCB"


def test_changes_never_drop_as_a_stretch_grows():
    # the Why it works card: from start 0, the changes needed only go up
    row = [changes(EX, 0, j) for j in range(9)]
    assert row == [0, 0, 1, 2, 3, 3, 4, 4, 5]
    assert row == sorted(row)
    rng = random.Random(5)
    for _ in range(500):
        t = "".join(rng.choice("ABCD") for _ in range(rng.randint(1, 12)))
        for i in range(len(t)):
            r = [changes(t, i, j) for j in range(i, len(t))]
            assert r == sorted(r)


def test_walk_trace_window():
    assert trace_window(EX, 2) == [
        (0, 0, [], 1, 0, 1),
        (1, 0, [], 2, 0, 2),
        (2, 0, [], 3, 1, 3),
        (3, 0, [], 4, 2, 4),
        (4, 1, [1], 4, 2, 4),
        (5, 1, [], 5, 2, 5),
        (6, 2, [2], 5, 2, 5),
        (7, 2, [], 6, 2, 6),
        (8, 4, [3, 4], 5, 2, 6),
    ]


def test_walk_trace_fast():
    assert trace_fast(EX, 2) == [
        (0, 0, 1, 1, 1, False),
        (1, 0, 2, 2, 2, False),
        (2, 0, 2, 2, 3, False),
        (3, 0, 2, 2, 4, False),
        (4, 1, 2, 2, 4, True),
        (5, 1, 3, 3, 5, False),
        (6, 2, 3, 3, 5, True),
        (7, 2, 4, 4, 6, False),
        (8, 3, 4, 3, 6, True),  # the top record says 4, the window really has 3
    ]
    # the last window CBBABC needs three changes, more than k, yet its length equals the answer
    assert changes(EX, 3, 8) == 3 and longest_fast(EX, 2) == 6


def test_watch_out_bug():
    # on the Watch out card: BBABCBB with one change really allows four, the bug says six
    assert forgets_to_remove("BBABCBB", 1) == 6
    assert longest_brute("BBABCBB", 1) == 4
    assert changes("BBABCBB", 1, 6) == 2  # six letters need two changes, more than k
    rng = random.Random(3)
    wrong = sum(forgets_to_remove(s, 1) != naive(s, 1) for s in
                ("".join(rng.choice("ABC") for _ in range(rng.randint(1, 9))) for _ in range(500)))
    assert wrong > 0


def test_edges():
    for f in RUNGS:
        assert f("A", 0) == 1
        assert f("A", 1) == 1
        assert f("ABCD", 0) == 1
        assert f("AAAA", 0) == 4
        assert f("AABBB", 0) == 3
        assert f("ABCD", 4) == 4  # k as large as the string: change everything
        assert f("ABCD", 3) == 4
        assert f("ABCDE", 2) == 3
        assert f("AB", 0) == 1
    big = "AB" * 50000
    assert longest_fast(big, 0) == 1
    assert longest_fast(big, 100000) == 100000
    assert longest_fast(big, 50000) == 100000
    assert longest_fast(big, 1) == 3 and longest_window(big, 1) == 3


def test_random_against_brute():
    rng = random.Random(11)
    for _ in range(3000):
        n = rng.randint(1, 14)
        alpha = rng.choice(["AB", "ABC", "ABCDEF", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"])
        s = "".join(rng.choice(alpha) for _ in range(n))
        k = rng.randint(0, n)
        exp = naive(s, k)
        assert longest_brute(s, k) == exp
        assert longest_window(s, k) == exp
        assert longest_fast(s, k) == exp
        assert trace_window(s, k)[-1][5] == exp
        assert len(s) - trace_fast(s, k)[-1][1] == exp

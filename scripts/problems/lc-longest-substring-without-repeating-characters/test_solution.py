import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (  # noqa: E402
    brute_reads, brute_runs, brute_runs_fast, jump_moves, jump_no_max_trace, jump_trace,
    longest_brute, longest_jump, longest_jump_no_max, longest_oracle, longest_window,
    window_moves, window_trace,
)

EX = "pqrqstpu"  # the short's example
RUNGS = [longest_brute, longest_window, longest_jump]
COST = "".join(chr(33 + i % 90) for i in range(100_000))  # 100,000 characters cycling through 90 different ones


def test_official_examples():
    for f in RUNGS + [longest_oracle]:
        assert f("abcabcbb") == 3
        assert f("bbbbb") == 1
        assert f("pwwkew") == 3


def test_edge_cases():
    for f in RUNGS + [longest_oracle]:
        assert f("") == 0
        assert f("a") == 1
        assert f(" ") == 1
        assert f("au") == 2
        assert f("aaaa") == 1
        assert f("abcdef") == 6
        assert f("dvdf") == 3
        assert f("abba") == 2
        assert f("tmmzuxt") == 5
        assert f("a b a") == 3          # spaces count as characters
        assert f("a1!a1!") == 3         # digits and symbols too
        assert f("Aa") == 2             # upper and lower case differ


def test_our_example():
    for f in RUNGS + [longest_oracle]:
        assert f(EX) == 6
    assert len(EX) == 8
    # the best stretch is "rqstpu", at indexes 2 to 7, and it is not the first run
    best = [(i, j) for i in range(8) for j in range(i + 1, 9) if len(set(EX[i:j])) == j - i and j - i == 6]
    assert best == [(2, 8)]


def test_brute_runs_trace():
    # the staircase: each start runs until a repeat or the end
    assert brute_runs(EX) == [
        (0, 3, 3), (1, 3, 3), (2, 8, None), (3, 8, None), (4, 8, None), (5, 8, None), (6, 8, None), (7, 8, None),
    ]
    assert [e - s for s, e, _ in brute_runs(EX)] == [3, 2, 6, 5, 4, 3, 2, 1]
    assert [r[2] for r in brute_runs(EX)] == [3, 3, None, None, None, None, None, None]
    assert sum(e - s for s, e, _ in brute_runs(EX)) == 26
    # reads per letter: how many starts read each letter
    reads = [sum(1 for s, e, _ in brute_runs(EX) if s <= k < e) for k in range(8)]
    assert reads == [1, 2, 3, 2, 3, 4, 5, 6]
    assert sum(reads) == 26


def test_window_trace():
    t = window_trace(EX)
    assert [x[2] for x in t] == [[], [], [], [0, 1], [], [], [], []]   # the repeat q drops p and q
    assert [x[3] for x in t] == [0, 0, 0, 2, 2, 2, 2, 2]               # left edge after each letter
    assert [x[4] for x in t] == [1, 2, 3, 2, 3, 4, 5, 6]               # window length
    assert [x[5] for x in t] == [1, 2, 3, 3, 3, 4, 5, 6]               # best so far
    assert window_moves(EX) == 8 + 2


def test_jump_trace():
    t = jump_trace(EX)
    assert [x[2] for x in t] == [None, None, None, 1, None, None, 0, None]  # last seen before
    assert [x[3] for x in t] == [0, 0, 0, 0, 2, 2, 2, 2]                    # left before
    assert [x[4] for x in t] == [0, 0, 0, 2, 2, 2, 2, 2]                    # left after
    assert [x[5] for x in t] == [1, 2, 3, 2, 3, 4, 5, 6]
    assert [x[6] for x in t] == [1, 2, 3, 3, 3, 4, 5, 6]
    # the second p comes in at index 6: its last position, 0, is stale (left is already 2)
    assert t[6][2] == 0 and t[6][3] == 2 and t[6][4] == 2


def test_no_max_bug():
    assert longest_jump_no_max(EX) == 7 != 6
    t = jump_no_max_trace(EX)
    assert [x[4] for x in t] == [0, 0, 0, 2, 2, 2, 1, 1]                    # left drags back to 1 at the second p
    assert [x[5] for x in t] == [1, 2, 3, 2, 3, 4, 6, 7]
    assert longest_jump_no_max("abba") == 3 != 2


def test_cost_counts():
    # computed once for the Cost card: 100,000 characters cycling through 90 different ones
    assert len(COST) == 100_000 and len(set(COST)) == 90
    assert longest_jump(COST) == 90 == longest_window(COST)
    assert brute_reads(COST) == 9_095_905
    # check the fast count against the plain loops on a smaller cycle
    small = "".join(chr(33 + i % 9) for i in range(200))
    assert brute_reads(small) == sum(e - s + (1 if st is not None else 0) for s, e, st in brute_runs(small))
    assert window_moves(COST) == 100_000 + (100_000 - 90)
    assert jump_moves(COST) == 100_000


def test_fast_runs_match_slow():
    rng = random.Random(1)
    for _ in range(500):
        s = "".join(rng.choice("ab c1!") for _ in range(rng.randint(0, 16)))
        assert brute_runs_fast(s) == brute_runs(s), s


def test_random_against_oracle():
    rng = random.Random(7)
    for _ in range(3000):
        alpha = rng.choice(["a", "ab", "abc", "ab1", "a !", "abcde", "abcdefgh", "ab c1!#"])
        s = "".join(rng.choice(alpha) for _ in range(rng.randint(0, 14)))
        want = longest_oracle(s)
        assert longest_brute(s) == want, s
        assert longest_window(s) == want, s
        assert longest_jump(s) == want, s
        assert longest_jump_no_max(s) >= want, s


def test_no_max_bug_is_real():
    rng = random.Random(3)
    wrong = 0
    for _ in range(2000):
        s = "".join(rng.choice("abcd") for _ in range(rng.randint(0, 10)))
        wrong += longest_jump_no_max(s) != longest_oracle(s)
    assert wrong > 100

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (  # noqa: E402
    brute_reads, brute_runs, covers, min_window, min_window_brute, min_window_oracle,
    min_window_spare_bug, trace, window_moves,
)

S, T = "DEOOGXDE", "DOG"  # the short's example
RUNGS = [min_window_brute, min_window]


def test_official_examples():
    for f in RUNGS + [min_window_oracle]:
        assert f("ADOBECODEBANC", "ABC") == "BANC"
        assert f("a", "a") == "a"
        assert f("a", "aa") == ""


def test_our_example():
    for f in RUNGS + [min_window_oracle]:
        assert f(S, T) == "OGXD"
    # the answer is the only covering stretch of length 4, and nothing shorter covers
    fours = [i for i in range(len(S) - 3) if covers(S[i:i + 4], T)]
    assert fours == [3]
    assert not any(covers(S[i:i + 3], T) for i in range(len(S) - 2))
    # the problem card: some stretches that hold D, O and G
    assert covers("DEOOG", T) and covers("EOOGXD", T) and covers(S, T)
    assert not covers("DEOO", T) and not covers("GXDE", T)


def test_rules_examples():
    # every copy counts: two O's are needed
    for f in RUNGS + [min_window_oracle]:
        assert f("GOXD", "GOOD") == ""
        assert f("GOXDOE", "GOOD") == "GOXDO"
        # case matters
        assert f("DOG", "dog") == ""
        assert f("dOG", "DOG") == ""
        # t longer than s
        assert f("DO", "DOG") == ""


def test_think_first():
    # once a stretch from D holds everything, growing it only makes it longer
    assert covers("DEOOG", T) and covers("DEOOGX", T)
    # the stretch EOOGXD can lose E, and then a spare O, and still hold everything
    assert covers("OOGXD", T) and covers("OGXD", T) and not covers("GXD", T)


def test_brute_runs():
    assert brute_runs(S, T) == [(0, 4), (1, 6), (2, 6), (3, 6), (4, None), (5, None), (6, None), (7, None)]
    assert brute_reads(S, T) == 5 + 6 + 5 + 4 + 4 + 3 + 2 + 1 == 30


def test_walk_trace():
    assert trace(S, T) == [
        ("in", 0, "D", 1, 2),
        ("in", 1, "E", 1, 2),
        ("in", 2, "O", 1, 1),
        ("in", 3, "O", 2, 1),
        ("in", 4, "G", 1, 0),
        ("check", 0, 4, 5),
        ("out", 0, "D", 0, 1),
        ("in", 5, "X", 1, 1),
        ("in", 6, "D", 1, 0),
        ("check", 1, 6, 5),
        ("out", 1, "E", 0, 0),
        ("check", 2, 6, 5),
        ("out", 2, "O", 1, 0),
        ("check", 3, 6, 4),
        ("out", 3, "O", 0, 1),
        ("in", 7, "E", 1, 1),
    ]
    assert window_moves(S) == 16
    # checks that do not beat the best keep it: six letters, then a tie at five
    checks = [(e[2] - e[1] + 1, e[3]) for e in trace(S, T) if e[0] == "check"]
    assert checks == [(5, 5), (6, 5), (5, 5), (4, 4)]
    moves = sum(1 for e in trace(S, T) if e[0] in ("in", "out"))
    assert moves == 8 + 4 == 12


def test_watch_out_bug():
    # counting a spare O as a needed letter ends the walk with no D in the answer
    assert min_window_spare_bug(S, T) == "OOG"
    assert not covers("OOG", T)
    # missing already hits zero at the second O, before any G has arrived
    assert min_window_spare_bug("DEOO", T) == "DEOO" and not covers("DEOO", T)


def test_cost_numbers():
    # worst case for the obvious way: the only needed letter sits at the very end
    for m in range(1, 60):
        s = "a" * (m - 1) + "b"
        assert brute_reads(s, "b") == m * (m + 1) // 2
    m = 100_000
    assert m * (m + 1) // 2 == 5_000_050_000  # about five billion reads
    assert window_moves("x" * m) == 200_000  # at most two hundred thousand moves
    # 26 small and 26 capital letters
    assert len("abcdefghijklmnopqrstuvwxyz") * 2 == 52


def test_rereads_card():
    # how many starts read each letter of the example
    reads = [0] * len(S)
    for start, stop in brute_runs(S, T):
        end = stop if stop is not None else len(S) - 1
        for i in range(start, end + 1):
            reads[i] += 1
    assert reads == [1, 2, 3, 4, 5, 5, 6, 4] and sum(reads) == 30


def test_edge_cases():
    for f in RUNGS:
        assert f("DOG", "DOG") == "DOG"
        assert f("GOD", "DOG") == "GOD"
        assert f("XXXX", "D") == ""
        assert f("XDX", "D") == "D"
        assert f("ab" * 10, "b") == "b"


def test_random_against_oracle():
    rng = random.Random(76)
    for _ in range(3000):
        s = "".join(rng.choice("abcAB") for _ in range(rng.randint(1, 14)))
        t = "".join(rng.choice("abcAB") for _ in range(rng.randint(1, 5)))
        want = min_window_oracle(s, t)
        for f in RUNGS:
            got = f(s, t)
            # LeetCode promises a unique answer; when ties exist, any shortest covering stretch is fine
            assert len(got) == len(want), (f.__name__, s, t, got, want)
            assert (got == "") == (want == "")
            if got:
                assert covers(got, t) and got in s


def test_random_unique_answers():
    rng = random.Random(7)
    checked = 0
    while checked < 1000:
        s = "".join(rng.choice("DOGXE") for _ in range(rng.randint(1, 12)))
        t = "".join(rng.choice("DOG") for _ in range(rng.randint(1, 4)))
        want = min_window_oracle(s, t)
        if want:
            k = len(want)
            if sum(covers(s[i:i + k], t) for i in range(len(s) - k + 1)) != 1:
                continue
        checked += 1
        for f in RUNGS:
            assert f(s, t) == want, (f.__name__, s, t)


def test_large_input_runs_fast():
    rng = random.Random(1)
    s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(100_000))
    t = "".join(rng.choice("abcdefghij") for _ in range(30))
    got = min_window(s, t)
    assert covers(got, t)

import os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (SWAPS, halves_steps, reverse_bits, reverse_bits_early_stop,
                      reverse_bits_halves, reverse_bits_text, trace)

RUNGS = [reverse_bits_text, reverse_bits, reverse_bits_halves]


def brute(n):
    """Independent reference: bit i goes to place 31 - i."""
    out = 0
    for i in range(32):
        if (n >> i) & 1:
            out |= 1 << (31 - i)
    return out


# official LeetCode examples
OFFICIAL = [(43261596, 964176192), (2147483644, 1073741822)]
OWN = [(0, 0), (2, 1 << 30), (22, 1744830464), (2 ** 31 - 2, 2 ** 31 - 2), (4, 1 << 29),
       (6, (1 << 30) + (1 << 29)), (12, (1 << 29) + (1 << 28))]


def test_official_examples():
    for f in RUNGS:
        for n, want in OFFICIAL:
            assert f(n) == want, (f.__name__, n)


def test_own_examples_and_edges():
    for f in RUNGS:
        for n, want in OWN:
            assert f(n) == want, (f.__name__, n)
    assert brute(22) == 1744830464


def test_full_range_edges():
    for f in RUNGS:  # the rungs also work on the whole unsigned range
        for n in (1, 2 ** 31, 2 ** 32 - 1, 0xAAAAAAAA, 0x55555555):
            assert f(n) == brute(n), (f.__name__, n)


def test_random_against_brute():
    rng = random.Random(190)
    for _ in range(3000):
        n = rng.randrange(0, 2 ** 31 - 1, 2)  # the official domain: even, below 2^31 - 1
        want = brute(n)
        assert all(f(n) == want for f in RUNGS), n
    for _ in range(1000):
        n = rng.randrange(0, 2 ** 32)
        want = brute(n)
        assert all(f(n) == want for f in RUNGS), n


def test_reversing_twice_is_identity():
    rng = random.Random(7)
    for _ in range(500):
        n = rng.randrange(0, 2 ** 32)
        assert reverse_bits(reverse_bits(n)) == n


def test_walk_trace_eight_bits():
    # the exact walk the short shows: n = 22 with 8 bits
    t = trace(22, 8)
    assert [x[0] for x in t] == [0, 1, 1, 0, 1, 0, 0, 0]
    assert [x[1] for x in t] == [11, 5, 2, 1, 0, 0, 0, 0]
    assert [x[2] for x in t] == [0, 1, 3, 6, 13, 26, 52, 104]
    assert format(22, "08b") == "00010110" and format(104, "08b") == "01101000"


def test_halves_steps_eight_bits():
    s = halves_steps(22, 8)
    assert [format(v, "08b") for v in s] == ["00010110", "01100001", "10010100", "01101000"]
    assert s[-1] == 104
    for n in range(256):
        assert halves_steps(n, 8)[-1] == int(format(n, "08b")[::-1], 2)
    assert [k for k, _ in SWAPS] == [16, 8, 4, 2, 1]


def test_early_stop_bug():
    assert reverse_bits_early_stop(22) == 13  # the walk's result after five turns
    assert reverse_bits_early_stop(22) != reverse_bits(22)
    assert reverse_bits_early_stop(0) == 0
    assert reverse_bits_early_stop(2) == 1 and reverse_bits(2) == 1 << 30


def test_cover_and_card_numbers():
    assert format(22, "032b") == "0" * 27 + "10110"
    assert format(reverse_bits(22), "032b") == "01101" + "0" * 27
    assert reverse_bits(22) == 1744830464

import random

from solution import (BYTE_TABLE, hamming_weight, hamming_weight_shift,
                      hamming_weight_table, trace_clear, trace_shift)

RUNGS = [hamming_weight_shift, hamming_weight, hamming_weight_table]
TOP = 2**31 - 1


def brute(n):
    # straight from the statement: write n in binary, count the ones
    bits = []
    while n > 0:
        bits.append(n % 2)
        n //= 2
    return sum(1 for b in bits if b == 1)


def check(n, want):
    assert brute(n) == want
    assert bin(n).count("1") == want
    for f in RUNGS:
        assert f(n) == want, (f.__name__, n)


def test_official_examples():
    check(11, 3)
    check(128, 1)
    check(2147483645, 30)


def test_our_examples():
    check(180, 4)           # 10110100, the example in the short
    check(12, 2)
    check(10, 2)


def test_edge_cases():
    check(1, 1)
    check(2, 1)
    check(2**30, 1)         # one bit, at the top
    check(TOP, 31)          # all thirty one ones
    check(TOP - 1, 30)
    check(255, 8)
    check(256, 1)
    check(2**16 + 1, 2)


def test_bug_while_n_greater_than_one():
    def buggy(n):
        count = 0
        while n > 1:    # forgets the last bit
            count += n & 1
            n >>= 1
        return count
    assert buggy(1) == 0 and hamming_weight_shift(1) == 1
    assert buggy(180) == 3 and hamming_weight_shift(180) == 4


def test_shift_trace():
    ev = trace_shift(180)
    assert [e[0] for e in ev] == [0, 0, 1, 0, 1, 1, 0, 1]
    assert [e[1] for e in ev] == [180, 90, 45, 22, 11, 5, 2, 1]
    assert [e[2] for e in ev] == [0, 0, 1, 1, 2, 3, 3, 4]


def test_clear_trace():
    assert trace_clear(180) == [
        (180, 179, 176, 1),
        (176, 175, 160, 2),
        (160, 159, 128, 3),
        (128, 127, 0, 4),
    ]


def test_binary_strings_in_the_figures():
    assert format(180, "08b") == "10110100"
    assert format(179, "08b") == "10110011"
    assert format(176, "08b") == "10110000"
    assert format(175, "08b") == "10101111"
    assert format(160, "08b") == "10100000"
    assert format(159, "08b") == "10011111"
    assert format(12, "04b") == "1100" and format(10, "04b") == "1010"
    assert 12 & 10 == 8


def test_trace_lengths():
    assert len(trace_shift(128)) == 8 and len(trace_clear(128)) == 1
    assert len(trace_shift(2**30)) == 31 and len(trace_clear(2**30)) == 1
    assert len(trace_shift(TOP)) == 31 and len(trace_clear(TOP)) == 31


def test_trace_steps_equal_set_bits():
    rng = random.Random(5)
    for _ in range(1000):
        n = rng.randint(1, TOP)
        assert len(trace_clear(n)) == brute(n)
        assert len(trace_shift(n)) == n.bit_length()
        assert trace_shift(n)[-1][2] == brute(n)


def test_byte_table():
    assert len(BYTE_TABLE) == 256
    for b in range(256):
        assert BYTE_TABLE[b] == bin(b).count("1")


def test_random_against_brute():
    rng = random.Random(1)
    for k in range(4000):
        if k % 4 == 0:
            n = rng.randint(1, TOP)
        elif k % 4 == 1:
            n = rng.randint(1, 1000)
        elif k % 4 == 2:
            n = 1 << rng.randint(0, 30)             # a single one
            if rng.random() < 0.5:
                n |= 1 << rng.randint(0, 30)
        else:
            n = TOP ^ (1 << rng.randint(0, 30))     # almost all ones
            if n == 0:
                n = 1
        want = brute(n)
        for f in RUNGS:
            assert f(n) == want, (f.__name__, n)


def test_every_small_number():
    for n in range(1, 5000):
        w = brute(n)
        assert all(f(n) == w for f in RUNGS)

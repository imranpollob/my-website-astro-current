import random

import pytest

from solution import (all_decodings, decode_bad_pair, decode_memo, decode_plain, decode_table, letters,
                      num_decodings, plain_calls, plain_calls_ones, table_trace, two_trace)

RUNGS = [decode_plain, decode_memo, decode_table, num_decodings]
FAST = [decode_memo, decode_table, num_decodings]


def brute(s):
    """Independent check: try every way to cut the string at the gaps between digits."""
    n = len(s)
    total = 0
    for mask in range(1 << max(n - 1, 0)):
        pieces, start = [], 0
        for gap in range(n - 1):
            if mask >> gap & 1:
                pieces.append(s[start:gap + 1])
                start = gap + 1
        pieces.append(s[start:])
        if all(p[0] != "0" and 1 <= int(p) <= 26 for p in pieces):
            total += 1
    return total


# ---------- official examples ----------
@pytest.mark.parametrize("s, want", [("12", 2), ("226", 3), ("06", 0), ("11106", 2)])
def test_official(s, want):
    for f in RUNGS:
        assert f(s) == want, (f.__name__, s)


# ---------- edge cases from The rules ----------
def test_single_digits():
    for f in RUNGS:
        assert f("0") == 0
        for d in "123456789":
            assert f(d) == 1, (f.__name__, d)


def test_zero_rules():
    for f in RUNGS:
        assert f("10") == 1 and f("20") == 1       # ten and twenty are codes
        assert f("30") == 0 and f("00") == 0       # thirty is not, zero alone is not
        assert f("100") == 0 and f("1001") == 0    # a zero after a zero, or after a one that is used up
        assert f("2101") == 1                      # 2 10 1
        assert f("27") == 1 and f("26") == 2       # twenty six is a code, twenty seven is not
        assert f("0123") == 0 and f("06") == 0     # a leading zero kills it


def test_undecodable_returns_zero():
    for f in RUNGS:
        assert f("306") == 0
        assert f("1230") == 0
        assert f("300") == 0


def test_longest_input():
    # up to 100 digits; only cases whose answer fits in 32 bits are valid tests, but the fast rungs also handle 100
    for f in FAST:
        assert f("1" * 45) == 1_836_311_903
        assert f("1" * 100) == 573_147_844_013_817_084_101   # Fibonacci 101: not a valid test, but the loop is exact
        assert f("27" * 50) == 1
        assert f("10" * 50) == 1
        assert f("9" * 100) == 1
    assert 1_836_311_903 < 2**31 - 1 < 1_836_311_903 * 2


def test_letters():
    assert letters("1") == "A" and letters("26") == "Z" and letters("10") == "J"


# ---------- the numbers on the cards ----------
def test_problem_card_116():
    ways = all_decodings("116")
    assert ways == [["1", "1", "6"], ["1", "16"], ["11", "6"]]
    assert "".join(letters(c) for c in ways[0]) == "AAF"
    assert "".join(letters(c) for c in ways[1]) == "AP"
    assert "".join(letters(c) for c in ways[2]) == "KF"
    assert len(ways) == 3 == brute("116")
    # think-first card: cut off the last code
    ends_one = [w for w in ways if len(w[-1]) == 1]
    ends_two = [w for w in ways if len(w[-1]) == 2]
    assert sorted(w[:-1] for w in ends_one) == sorted(all_decodings("11")) and len(ends_one) == 2
    assert sorted(w[:-1] for w in ends_two) == sorted(all_decodings("1")) and len(ends_two) == 1


def test_main_example():
    s = "1720217"
    for f in RUNGS:
        assert f(s) == 6
    ways, gates = table_trace(s)
    assert ways == [1, 1, 2, 2, 2, 2, 4, 6]
    assert gates == {1: (True, False), 2: (True, True), 3: (True, False), 4: (False, True),
                     5: (True, False), 6: (True, True), 7: (True, True)}
    assert all_decodings(s) == [["1", "7", "20", "2", "1", "7"], ["1", "7", "20", "2", "17"], ["1", "7", "20", "21", "7"],
                                ["17", "20", "2", "1", "7"], ["17", "20", "2", "17"], ["17", "20", "21", "7"]]
    assert len(all_decodings(s)) == 6 == brute(s)
    # the walk, gate by gate
    assert s[0:1] == "1" and s[1] == "7" and s[0:2] == "17"
    assert s[2] == "2" and s[1:3] == "72"        # seventy two: shut
    assert s[3] == "0" and s[2:4] == "20"        # zero alone shut, twenty open
    assert s[4] == "2" and s[3:5] == "02"        # zero two: shut
    assert s[5] == "1" and s[4:6] == "21"
    assert s[6] == "7" and s[5:7] == "17"


def test_why_it_works_card():
    ways = all_decodings("172021")
    assert len(ways) == 4 == decode_table("172021")
    ends_one = [w for w in ways if w[-1] == "1" and len(w) > 0 and len(w[-1]) == 1]
    ends_two = [w for w in ways if len(w[-1]) == 2]
    assert len(ends_one) == 2 == num_decodings("17202")
    assert len(ends_two) == 2 == num_decodings("1720")
    assert sorted(w[:-1] for w in ends_one) == sorted(all_decodings("17202"))
    assert sorted(w[:-1] for w in ends_two) == sorted(all_decodings("1720"))


def test_quiz_numbers():
    # think-before-you-tap: a decoding of 116 ends with 16, what is left is 1
    assert all_decodings("116")[1] == ["1", "16"]
    # string ending in thirty: neither gate is open
    assert decode_table("530") == 0 and table_trace("530")[1][3] == (False, False)
    # last digit zero, pair twenty: only the pair gate adds
    assert table_trace("120")[1][3] == (False, True)
    assert num_decodings("0" + "1") == 0


def test_cost_card_calls():
    s = "1720217"
    assert plain_calls(s) == [6, 3, 3, 0, 3, 2, 1, 1]
    assert sum(plain_calls(s)) == 19
    assert plain_calls_ones(45) == 4_807_526_975
    assert plain_calls_ones(5) == sum(plain_calls("11111"))
    assert plain_calls_ones(30) == sum(plain_calls("1" * 30))


def test_two_variable_trace():
    assert two_trace("1720217") == [(1, 1), (1, 2), (2, 2), (2, 2), (2, 2), (2, 4), (4, 6)]
    assert len(two_trace("1" * 45)) - 1 == 44
    assert len(two_trace("1" * 100)) - 1 == 99
    assert two_trace("0123") == []


def test_watch_out_bug():
    assert decode_bad_pair("306") == 1 != num_decodings("306") == 0
    assert decode_bad_pair("06") == 0          # the leading zero is caught first
    assert decode_bad_pair("1206") != num_decodings("1206")
    assert num_decodings("1206") == 1 and decode_bad_pair("1206") == 3


# ---------- random cases against the brute force ----------
def test_random_against_brute():
    rng = random.Random(91)
    for _ in range(1500):
        n = rng.randint(1, 12)
        alphabet = rng.choice(["0123456789", "012", "0126", "12", "1237", "0120"])
        s = "".join(rng.choice(alphabet) for _ in range(n))
        want = brute(s)
        for f in RUNGS:
            assert f(s) == want, (f.__name__, s)
        assert len(all_decodings(s)) == want


def test_random_long_fast_rungs_agree():
    rng = random.Random(7)
    for _ in range(1500):
        n = rng.randint(1, 100)
        alphabet = rng.choice(["0123456789", "012", "12", "1237", "0120", "11112"])
        s = "".join(rng.choice(alphabet) for _ in range(n))
        a = num_decodings(s)
        assert decode_table(s) == decode_memo(s) == a, s


def test_random_plain_matches_loop_medium():
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(1, 18)
        s = "".join(rng.choice("0112267") for _ in range(n))
        assert decode_plain(s) == num_decodings(s)


def test_every_prefix_follows_the_gate_rule():
    rng = random.Random(5)
    for _ in range(300):
        s = "".join(rng.choice("0123456789") for _ in range(rng.randint(2, 30)))
        ways, gates = table_trace(s)
        for i in range(1, len(s) + 1):
            one_ok, two_ok = gates[i]
            assert ways[i] == (ways[i - 1] if one_ok else 0) + (ways[i - 2] if two_ok else 0)
            assert ways[i] == decode_table(s[:i])

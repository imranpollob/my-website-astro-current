import itertools
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (single_number, single_number_scan, single_number_set,
                      trace_scan, trace_set, trace_xor)

RUNGS = [single_number_scan, single_number_set, single_number]
EXAMPLE = [8, 3, 10, 8, 5, 3, 10]          # the short's example: 5 is alone
GROWS = [4, 6, 9, 11, 2, 4, 6, 9, 11]      # the set-cost card: every first copy arrives first


def brute(nums):
    once = [v for v, c in Counter(nums).items() if c == 1]
    assert len(once) == 1 and all(c in (1, 2) for c in Counter(nums).values())
    return once[0]


def check(nums):
    want = brute(nums)
    for f in RUNGS:
        assert f(list(nums)) == want, (f.__name__, nums)


def test_official_examples():
    for nums, want in [([2, 2, 1], 1), ([4, 1, 2, 1, 2], 4), ([1], 1)]:
        for f in RUNGS:
            assert f(nums) == want


def test_edge_cases():
    for f in RUNGS:
        assert f([-4]) == -4                       # one number
        assert f([0]) == 0
        assert f([7, 0, 7]) == 0                   # the answer is zero
        assert f([-3, 2, -3]) == 2                 # negative pair
        assert f([6, -9, 6]) == -9                 # negative answer
        assert f([30_000, -30_000, 30_000]) == -30_000
        assert f([-30_000, 30_000, -30_000]) == 30_000
        assert f([5, -5, 5]) == -5                 # a number and its negative are not a pair


def test_every_order_gives_the_same_answer():
    for order in itertools.permutations([8, 3, 5, 8, 3]):
        check(list(order))


def test_random_against_brute():
    rng = random.Random(1)
    for _ in range(3000):
        pool = rng.sample(range(-30_000, 30_001) if rng.random() < 0.5 else range(-8, 9), rng.randint(1, 9))
        nums = [pool[0]] + pool[1:] * 2
        rng.shuffle(nums)
        check(nums)
        assert trace_scan(nums)[1] == trace_set(nums)[1] == trace_xor(nums)[1] == brute(nums)


def test_input_is_not_changed():
    nums = list(EXAMPLE)
    for f in RUNGS:
        f(nums)
    assert nums == EXAMPLE


def test_trace_scan_walk():
    events, ans = trace_scan(EXAMPLE)
    assert ans == 5
    assert [(i, x, len(looked), p) for i, x, looked, p in events] == [
        (0, 8, 3, 3), (1, 3, 5, 5), (2, 10, 6, 6), (3, 8, 1, 0), (4, 5, 6, None)]
    assert sum(len(e[2]) for e in events) == 21


def test_trace_set_walk():
    events, ans = trace_set(EXAMPLE)
    assert ans == 5
    assert events == [(8, "add", [8]), (3, "add", [8, 3]), (10, "add", [8, 3, 10]), (8, "remove", [3, 10]),
                      (5, "add", [3, 10, 5]), (3, "remove", [10, 5]), (10, "remove", [5])]


def test_trace_set_cost_card():
    events, ans = trace_set(GROWS)
    check(GROWS)
    assert ans == 2
    assert [len(e[2]) for e in events] == [1, 2, 3, 4, 5, 4, 3, 2, 1]
    assert max(len(e[2]) for e in events) == 5 == (len(GROWS) + 1) // 2


def test_trace_xor_walk():
    events, ans = trace_xor(EXAMPLE)
    assert ans == 5
    assert [e[2] for e in events] == [8, 11, 1, 9, 12, 15, 5]
    assert [format(e[2], "04b") for e in events] == ["1000", "1011", "0001", "1001", "1100", "1111", "0101"]


def test_switch_card_numbers():
    assert format(10, "04b") == "1010" and format(5, "04b") == "0101"
    assert 10 ^ 10 == 0 and 0 ^ 5 == 5 and 10 ^ 5 ^ 10 == 5


def test_quiz_cases():
    assert single_number([6, 9, 6]) == 9       # the mid-deck quiz
    assert single_number([-4]) == -4           # final quiz edge case


def test_three_copies_break_the_trick():
    nums = [6, 6, 6, 9]                        # the watch-out card: not a valid input
    assert single_number(nums) == 15 and 15 not in nums


def test_negative_numbers_cancel():
    rng = random.Random(2)
    for _ in range(2000):
        a = rng.randint(-30_000, 30_000)
        assert a ^ a == 0 and a ^ 0 == a


def test_cost_numbers():
    # worst case for the scan: the single number last. Checked over every list for small n.
    for n in (1, 3, 5, 7):
        k = n // 2
        base = list(range(1, k + 1)) * 2 + [0]
        worst = max(sum(len(e[2]) for e in trace_scan(list(p))[0]) for p in set(itertools.permutations(base)))
        assert worst == (n * n - 1) // 2
    n = 29_999                                 # the largest odd length up to 30,000
    assert (n * n - 1) // 2 == 449_970_000     # "about 450 million looks"
    # the set: one step per number, and at most (n + 1) / 2 numbers waiting
    for n in (1, 3, 5, 7):
        base = list(range(1, n // 2 + 1)) * 2 + [0]
        peak = max(max(len(e[2]) for e in trace_set(list(p))[0]) for p in set(itertools.permutations(base)))
        assert peak == (n + 1) // 2
    assert (29_999 + 1) // 2 == 15_000

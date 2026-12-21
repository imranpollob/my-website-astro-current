import itertools
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (missing_number, missing_number_bug, missing_number_scan, missing_number_set,
                      missing_number_sum, trace_scan, trace_xor)

RUNGS = [missing_number_scan, missing_number_set, missing_number_sum, missing_number]


def brute(nums):
    gone = [k for k in range(len(nums) + 1) if k not in nums]
    assert len(gone) == 1
    return gone[0]


def check(nums):
    want = brute(nums)
    for f in RUNGS:
        assert f(list(nums)) == want, (f.__name__, nums)


def test_official_examples():
    for nums, want in [([3, 0, 1], 2), ([0, 1], 2), ([9, 6, 4, 2, 3, 5, 7, 0, 1], 8)]:
        for f in RUNGS:
            assert f(nums) == want


def test_edge_cases():
    for f in RUNGS:
        assert f([0]) == 1      # n = 1, the missing number is n
        assert f([1]) == 0      # n = 1, the missing number is 0
        assert f([0, 1, 2]) == 3
        assert f([1, 2, 3]) == 0
        assert f([2, 0]) == 1
    check(list(range(10_000)))              # missing 10000 (n)
    check(list(range(1, 10_001)))           # missing 0
    nums = list(range(10_001))
    nums.remove(7777)
    random.Random(0).shuffle(nums)
    assert missing_number(nums) == 7777 == missing_number_set(nums) == missing_number_sum(nums)


def test_the_example_in_the_short():
    nums = [3, 0, 5, 1, 4]
    check(nums)
    assert missing_number(nums) == 2
    events, ans = trace_scan(nums)
    assert ans == 2
    assert events == [(0, 2, 1), (1, 4, 3), (2, 5, None)]
    assert sum(e[1] for e in events) == 11
    events, ans = trace_xor(nums)
    assert ans == 2
    assert events == [(0, 3, 5, 6), (1, 0, 6, 7), (2, 5, 7, 0), (3, 1, 0, 2), (4, 4, 2, 2)]


def test_quiz_and_think_cases():
    assert missing_number([2, 4, 0, 1]) == 3       # the mid-deck quiz: range zero to four
    assert missing_number([1]) == 0                # final quiz edge case
    assert missing_number([0, 1, 2]) == 3          # the watch-out example
    assert missing_number_bug([0, 1, 2]) == 0      # the bug returns zero, not three
    assert [e[3] for e in trace_xor([0, 1, 2])[0]] == [3, 3, 3]
    s = []
    r = 0
    for i, x in enumerate([0, 1, 2]):
        r ^= i ^ x
        s.append(r)
    assert s == [0, 0, 0]


def test_bug_returns_missing_xor_n():
    rng = random.Random(5)
    differs = 0
    for _ in range(2000):
        n = rng.randint(1, 40)
        nums = list(range(n + 1))
        gone = rng.choice(nums)
        nums.remove(gone)
        rng.shuffle(nums)
        assert missing_number_bug(nums) == gone ^ n
        differs += missing_number_bug(nums) != gone
    assert differs == 2000      # n is at least one, so the bug never returns the right number


def test_cost_numbers():
    n = 10_000
    # worst case for the scan: the missing number is n and the list is in reverse order
    nums = list(range(n - 1, -1, -1))
    assert sum(e[1] for e in trace_scan(nums)[0]) == n * (n + 1) // 2 + n == 50_015_000
    # no list can cost more (checked exhaustively for small n)
    for m in range(1, 7):
        worst = max(sum(e[1] for e in trace_scan(list(p))[0])
                    for full in range(m + 1)
                    for p in itertools.permutations([v for v in range(m + 1) if v != full]))
        assert worst == m * (m + 1) // 2 + m
    assert n * (n + 1) // 2 == 50_005_000       # the total of zero to n is still small
    # the set: n inserts plus at most n + 1 lookups, the XOR loop: n steps
    assert n + (n + 1) == 20_001 and n == 10_000


def test_random_against_brute():
    rng = random.Random(1)
    for _ in range(3000):
        n = rng.randint(1, 30)
        nums = list(range(n + 1))
        nums.remove(rng.choice(nums))
        rng.shuffle(nums)
        check(nums)
        assert trace_scan(nums)[1] == brute(nums)
        assert trace_xor(nums)[1] == brute(nums)


def test_input_is_not_changed():
    nums = [3, 0, 1]
    for f in RUNGS:
        f(nums)
    assert nums == [3, 0, 1]

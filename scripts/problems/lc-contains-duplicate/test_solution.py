import random
from collections import Counter

from solution import (contains_duplicate, contains_duplicate_add_first, contains_duplicate_oneliner,
                      contains_duplicate_pairs, contains_duplicate_pairs_from_i,
                      contains_duplicate_sorted, trace_pairs, trace_set, trace_sorted)

RUNGS = [contains_duplicate_pairs, contains_duplicate_sorted, contains_duplicate, contains_duplicate_oneliner]
OURS = [5, 1, 7, 3, 9, 7]
DISTINCT = [5, 1, 7, 3, 9, 2]


def brute(nums):
    # straight from the statement: some value appears at least twice
    return max(Counter(nums).values()) >= 2


def check(nums):
    want = brute(nums)
    for f in RUNGS:
        before = list(nums)
        assert f(nums) is want, (f.__name__, nums)
        assert nums == before, f.__name__ + " changed its input"
    return want


def test_official_examples():
    assert check([1, 2, 3, 1]) is True
    assert check([1, 2, 3, 4]) is False
    assert check([1, 1, 1, 3, 3, 4, 3, 2, 4, 2]) is True


def test_our_examples():
    assert check(OURS) is True
    assert check(DISTINCT) is False


def test_edge_cases():
    assert check([4]) is False                       # one number cannot repeat
    assert check([4, 4]) is True                     # smallest repeat
    assert check([4, 5]) is False
    assert check([6, 6, 6, 6]) is True               # all equal
    assert check([0, 0]) is True                     # zeros
    assert check([0, -0]) is True
    assert check([-3, 3]) is False                   # opposites are not equal
    assert check([-5, 2, -5]) is True                # negatives
    assert check([10 ** 9, -10 ** 9]) is False       # the largest values allowed
    assert check([10 ** 9, 1, 10 ** 9]) is True
    assert check([-10 ** 9, 1, -10 ** 9]) is True
    assert check([7, 1, 2, 3, 4, 5, 6, 7]) is True   # first and last
    assert check([1, 2, 3, 4, 5, 6, 7, 7]) is True   # last two
    assert check([8, 8, 1, 2, 3, 4, 5, 6]) is True   # first two


def test_large_inputs():
    n = 100_000
    nums = list(range(-n // 2, n // 2))
    for f in (contains_duplicate_sorted, contains_duplicate, contains_duplicate_oneliner):
        assert f(nums) is False
        assert f(nums + [nums[n // 3]]) is True
    assert len(nums) == n


def test_random_against_brute_force():
    rng = random.Random(217)
    for _ in range(3000):
        n = rng.randint(1, 12)
        hi = rng.choice([3, 10, 50, 10 ** 9])
        nums = [rng.randint(-hi, hi) for _ in range(n)]
        check(nums)


def test_random_distinct_lists_are_false():
    rng = random.Random(7)
    for _ in range(500):
        n = rng.randint(1, 15)
        nums = rng.sample(range(-40, 40), n)
        assert check(nums) is False
        nums.insert(rng.randint(0, n), rng.choice(nums))
        assert check(nums) is True


def test_walk_trace_pairs():
    events, ans = trace_pairs(OURS)
    assert ans is True and len(events) == 12
    assert events[-1] == (2, 5, True)
    assert [e for e in events if e[2]] == [(2, 5, True)]
    assert events[:6] == [(0, 1, False), (0, 2, False), (0, 3, False), (0, 4, False), (0, 5, False), (1, 2, False)]
    ev, ans = trace_pairs(DISTINCT)
    assert ans is False and len(ev) == 15              # 6 numbers make 15 pairs


def test_walk_trace_sorted():
    s, events, ans = trace_sorted(OURS)
    assert s == [1, 3, 5, 7, 7, 9] and ans is True
    assert events == [(0, False), (1, False), (2, False), (3, True)]
    s, events, ans = trace_sorted(DISTINCT)
    assert s == [1, 2, 3, 5, 7, 9] and ans is False and len(events) == 5


def test_walk_trace_set():
    events, ans = trace_set(OURS)
    assert ans is True and len(events) == 6
    assert [e[:3] for e in events] == [(0, 5, False), (1, 1, False), (2, 7, False), (3, 3, False), (4, 9, False), (5, 7, True)]
    assert events[4][3] == [1, 3, 5, 7, 9]
    assert events[5][3] == [1, 3, 5, 7, 9]             # the repeat is never added
    events, ans = trace_set(DISTINCT)
    assert ans is False and len(events) == 6 and events[-1][3] == [1, 2, 3, 5, 7, 9]


def test_cost_numbers():
    import math
    n = 100_000
    assert n * (n - 1) // 2 == 4_999_950_000          # "about five billion"
    assert round(n * math.log2(n) / 1e6, 1) == 1.7     # "about one point seven million"


def test_the_bugs():
    # both bugs say true for a list where nothing repeats
    assert contains_duplicate_pairs_from_i(DISTINCT) is True
    assert contains_duplicate_add_first(DISTINCT) is True
    assert contains_duplicate_pairs_from_i([4]) is True
    assert contains_duplicate_add_first([4]) is True
    assert check([4]) is False

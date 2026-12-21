import itertools
import random

from solution import two_sum, two_sum_pairs, two_sum_store_first, trace_map, trace_pairs

RUNGS = [two_sum_pairs, two_sum]
OURS = ([4, 9, 5, 2, 8, 3], 10)


def all_pairs(nums, target):
    # straight from the statement: two different positions whose numbers add up to the target
    return [[i, j] for i, j in itertools.combinations(range(len(nums)), 2) if nums[i] + nums[j] == target]


def check(nums, target):
    want = all_pairs(nums, target)
    assert len(want) == 1, "the problem promises exactly one answer"
    for f in RUNGS:
        got = f(list(nums), target)
        assert sorted(got) == want[0], (f.__name__, nums, target, got)
        assert got[0] != got[1]
    return want[0]


def test_official_examples():
    assert check([2, 7, 11, 15], 9) == [0, 1]
    assert check([3, 2, 4], 6) == [1, 2]
    assert check([3, 3], 6) == [0, 1]


def test_our_example():
    assert check(*OURS) == [3, 4]
    assert two_sum(*OURS) == [3, 4]
    assert two_sum_pairs(*OURS) == [3, 4]


def test_edge_cases():
    assert check([1, 2], 3) == [0, 1]             # smallest input
    assert check([4, 4], 8) == [0, 1]             # two equal numbers pair up
    assert check([3, 8, 1, 3], 9) == [1, 2]        # a repeated number that is not the answer
    assert check([0, 4, 3, 0], 0) == [0, 3]       # zeros
    assert check([-3, 4, 3, 90], 0) == [0, 2]     # negatives
    assert check([-1, -2, -3, -4, -5], -8) == [2, 4]
    assert check([10 ** 9, -10 ** 9, 7], 0) == [0, 1]   # the largest values allowed
    assert check([10 ** 9, 5, 10 ** 9 - 5], 10 ** 9 + 5) == [0, 1]


def test_lone_half_does_not_pair_with_itself():
    # one 5 and target 10: the 5 must not be used twice
    nums = [4, 9, 5, 2, 8, 3]
    assert all_pairs(nums, 10) == [[3, 4]]
    for f in RUNGS:
        assert f(nums, 10) == [3, 4]


def test_store_first_bug():
    # storing before the lookup lets the 5 find itself
    assert two_sum_store_first(*OURS) == [2, 2]
    assert two_sum([4, 4], 8) == [0, 1]
    assert two_sum_store_first([4, 4], 8) == [0, 0]   # the bug breaks equal numbers too


def test_pairs_trace():
    events, ans = trace_pairs(*OURS)
    assert ans == [3, 4]
    assert len(events) == 13  # the thirteenth pair of fifteen
    assert events[0] == (0, 1, 13) and events[4] == (0, 5, 7)
    assert events[5] == (1, 2, 14) and events[8] == (1, 5, 12)
    assert events[9] == (2, 3, 7) and events[11] == (2, 5, 8)
    assert events[12] == (3, 4, 10)
    assert len(list(itertools.combinations(range(6), 2))) == 15


def test_map_trace():
    events, ans = trace_map(*OURS)
    assert ans == [3, 4]
    assert events == [
        (0, 4, 6, None, {4: 0}),
        (1, 9, 1, None, {4: 0, 9: 1}),
        (2, 5, 5, None, {4: 0, 9: 1, 5: 2}),
        (3, 2, 8, None, {4: 0, 9: 1, 5: 2, 2: 3}),
        (4, 8, 2, 3, {4: 0, 9: 1, 5: 2, 2: 3}),
    ]


def test_cost_numbers():
    n = 10_000
    assert n * (n - 1) // 2 == 49_995_000


def random_case(rng):
    n = rng.randint(2, 9)
    lo, hi = rng.choice([(-6, 6), (0, 12), (-30, 30), (-10 ** 9, 10 ** 9)])
    for _ in range(1000):
        nums = [rng.randint(lo, hi) for _ in range(n)]
        i, j = rng.sample(range(n), 2)
        target = nums[i] + nums[j]
        if len(all_pairs(nums, target)) == 1:
            return nums, target
    return None


def test_random_against_brute():
    rng = random.Random(1)
    done = 0
    dupes = 0
    while done < 3000:
        c = random_case(rng)
        if c is None:
            continue
        nums, target = c
        check(nums, target)
        done += 1
        dupes += len(set(nums)) < len(nums)
    assert dupes > 100  # repeated numbers are well exercised


def test_traces_agree():
    rng = random.Random(2)
    for _ in range(1500):
        c = random_case(rng)
        if c is None:
            continue
        nums, target = c
        assert trace_pairs(nums, target)[1] == two_sum_pairs(nums, target)
        assert trace_map(nums, target)[1] == two_sum(nums, target)


def test_long_input():
    n = 10_000
    nums = list(range(n))
    nums[-1], nums[-2] = 10 ** 9, 10 ** 9 - 7   # the only pair that reaches this target
    target = nums[-1] + nums[-2]
    assert sorted(two_sum(nums, target)) == [n - 2, n - 1]
    assert sorted(two_sum_pairs(nums[-300:], target)) == [298, 299]

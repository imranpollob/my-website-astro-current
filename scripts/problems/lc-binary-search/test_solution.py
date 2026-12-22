import random
from bisect import bisect_left

from solution import (search, search_jump, search_scan, search_stops_early, search_stuck,
                      trace_jump, trace_scan, trace_search)

RUNGS = [search_scan, search_jump, search]

NUMS = [-8, -3, 1, 6, 11, 15, 20, 27, 34, 42, 58, 71]


def check(nums, target, want):
    assert (nums.index(target) if target in nums else -1) == want
    for f in RUNGS:
        assert f(list(nums), target) == want, (f.__name__, nums, target)


def test_official_examples():
    check([-1, 0, 3, 5, 9, 12], 9, 4)
    check([-1, 0, 3, 5, 9, 12], 2, -1)


def test_our_examples():
    check(NUMS, 27, 7)
    check(NUMS, 9, -1)
    for i, x in enumerate(NUMS):
        check(NUMS, x, i)
    for t in (-9, -5, 0, 40, 72):
        check(NUMS, t, -1)


def test_edge_cases():
    check([5], 5, 0)                        # one number
    check([5], 4, -1)
    check([5], 6, -1)
    check([3, 8], 3, 0)
    check([3, 8], 8, 1)
    check([3, 8], 5, -1)
    check([-9999, 9999], -9999, 0)          # the limits
    check([-9999, 9999], 9999, 1)
    check([-9999, 9999], 0, -1)


def test_every_size_every_target():
    for n in range(1, 40):
        nums = list(range(-30, -30 + 3 * n, 3))
        for t in range(nums[0] - 2, nums[-1] + 3):
            check(nums, t, nums.index(t) if t in nums else -1)


def test_random_against_brute_force():
    rng = random.Random(704)
    for _ in range(3000):
        n = rng.randint(1, 60)
        nums = sorted(rng.sample(range(-9999, 10000), n))
        t = rng.choice(nums) if rng.random() < 0.6 else rng.randint(-9999, 9999)
        check(nums, t, nums.index(t) if t in nums else -1)


def test_low_ends_where_a_missing_number_would_go():
    rng = random.Random(35)
    for _ in range(2000):
        n = rng.randint(1, 30)
        nums = sorted(rng.sample(range(-100, 101), n))
        t = rng.randint(-120, 120)
        if t in nums:
            continue
        steps, ans, (low, high) = trace_search(nums, t)
        assert ans == -1 and low == high + 1 and low == bisect_left(nums, t)


def test_look_counts_at_the_limit():
    """10,000 numbers: the figures say 10,000, 200 and 14 looks at most."""
    nums = list(range(-5000, 5000))
    assert len(nums) == 10_000
    worst_scan = worst_jump = worst_bin = 0
    for t in list(nums) + [-5001, 5000]:
        seen, a = trace_scan(nums, t)
        jumps, walked, b = trace_jump(nums, t)
        steps, c, _ = trace_search(nums, t)
        assert a == b == c == search(nums, t)
        worst_scan = max(worst_scan, len(seen))
        worst_jump = max(worst_jump, len(jumps) + len(walked))
        worst_bin = max(worst_bin, len(steps))
    assert (worst_scan, worst_jump, worst_bin) == (10_000, 200, 14)


def test_log_bound_every_size():
    for n in range(1, 2001):
        nums = list(range(n))
        worst = max(len(trace_search(nums, t)[0]) for t in (-1, 0, n - 1, n))
        assert worst <= n.bit_length()


# ---------- the two slips ----------

def test_stopping_early_passes_both_official_examples_but_is_wrong():
    assert search_stops_early([-1, 0, 3, 5, 9, 12], 9) == 4
    assert search_stops_early([-1, 0, 3, 5, 9, 12], 2) == -1
    assert search_stops_early([5], 5) == -1 and search([5], 5) == 0
    assert search_stops_early([3, 8], 8) == -1 and search([3, 8], 8) == 1


def test_keeping_the_middle_can_loop_forever():
    assert search_stuck([3, 8], 8) is None and search([3, 8], 8) == 1
    assert search_stuck([3, 8], 8, limit=10_000) is None
    assert search_stuck([3, 8], 3) == 0


# ---------- the exact traces the figures show ----------

def test_trace_scan():
    seen, ans = trace_scan(NUMS, 27)
    assert seen == list(range(8)) and ans == 7          # eight looks
    seen, ans = trace_scan(NUMS, 9)
    assert seen == list(range(12)) and ans == -1


def test_trace_jump():
    jumps, walked, ans = trace_jump(NUMS, 27)
    assert jumps == [2, 5, 8] and walked == [6, 7] and ans == 7          # five looks


def test_trace_found():
    steps, ans, _ = trace_search(NUMS, 27)
    assert steps == [(0, 5, 11, "low"), (6, 8, 11, "high"), (6, 6, 7, "low"), (7, 7, 7, "hit")] and ans == 7
    assert [NUMS[m] for _, m, _, _ in steps] == [15, 34, 20, 27]


def test_trace_missing():
    steps, ans, ends = trace_search(NUMS, 9)
    assert steps == [(0, 5, 11, "high"), (0, 2, 4, "low"), (3, 3, 4, "low"), (4, 4, 4, "high")] and ans == -1
    assert [NUMS[m] for _, m, _, _ in steps] == [15, 1, 6, 11]
    assert ends == (4, 3) and bisect_left(NUMS, 9) == 4

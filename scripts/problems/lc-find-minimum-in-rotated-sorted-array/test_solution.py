import random

from solution import (find_min, find_min_bug, find_min_drop, find_min_scan,
                      trace_binary, trace_drop, trace_scan)

RUNGS = [find_min_scan, find_min_drop, find_min]


def rotate(sorted_nums, k):
    """Rotate right k times: the last number moves to the front, k times (statement)."""
    n = len(sorted_nums)
    k %= n
    return sorted_nums[n - k:] + sorted_nums[:n - k]


def brute(nums):
    return sorted(nums)[0]


def check(nums, want):
    assert brute(nums) == want
    for f in RUNGS:
        assert f(list(nums)) == want, (f.__name__, nums)


def test_official_examples():
    check([3, 4, 5, 1, 2], 1)
    check([4, 5, 6, 7, 0, 1, 2], 0)
    check([11, 13, 15, 17], 11)


def test_rotate_matches_statement():
    assert rotate([0, 1, 2, 4, 5, 6, 7], 4) == [4, 5, 6, 7, 0, 1, 2]
    assert rotate([0, 1, 2, 4, 5, 6, 7], 7) == [0, 1, 2, 4, 5, 6, 7]
    assert rotate([1, 2, 3, 4, 5], 3) == [3, 4, 5, 1, 2]


def test_our_examples():
    check([12, 15, 19, 23, 2, 4, 7, 9], 2)
    check([5, 8, 12, 16], 5)          # turned all the way round
    check([14, 3, 6, 9], 3)


def test_edge_cases():
    check([7], 7)                     # one number
    check([2, 1], 1)
    check([1, 2], 1)                  # turned all the way round
    check([-3, -1, 4, -9, -7], -9)    # negatives
    check([5000, -5000], -5000)
    check([-5000, 5000], -5000)
    check([2, 3, 4, 5, 1], 1)         # drop at the very end
    check([5, 1, 2, 3, 4], 1)         # drop right after the first number


def test_every_rotation_of_every_small_size():
    for n in range(1, 13):
        base = list(range(-4, -4 + 3 * n, 3))
        for k in range(1, n + 1):
            check(rotate(base, k), base[0])


def test_random_against_brute_force():
    rng = random.Random(153)
    for _ in range(3000):
        n = rng.randint(1, 60)
        base = sorted(rng.sample(range(-5000, 5001), n))
        k = rng.randint(1, n)
        nums = rotate(base, k)
        check(nums, base[0])


def test_random_big():
    rng = random.Random(7)
    for _ in range(40):
        n = rng.randint(1000, 5000)
        base = sorted(rng.sample(range(-5000, 5001), n))
        nums = rotate(base, rng.randint(1, n))
        check(nums, base[0])


def test_walk_trace_main_example():
    nums = [12, 15, 19, 23, 2, 4, 7, 9]
    events, idx = trace_binary(nums)
    assert events == [(0, 3, 7, "right"), (4, 5, 7, "left"), (4, 4, 5, "left")]
    assert idx == 4 and nums[idx] == 2


def test_walk_trace_in_order():
    nums = [5, 8, 12, 16]
    events, idx = trace_binary(nums)
    assert events == [(0, 1, 3, "left"), (0, 0, 1, "left")]
    assert idx == 0 and nums[idx] == 5


def test_scan_trace():
    nums = [12, 15, 19, 23, 2, 4, 7, 9]
    ev = trace_scan(nums)
    assert [b for _, b in ev] == [12, 12, 12, 12, 2, 2, 2, 2]
    assert len(ev) == 8


def test_drop_trace():
    nums = [12, 15, 19, 23, 2, 4, 7, 9]
    ev, idx = trace_drop(nums)
    assert ev == [(0, False), (1, False), (2, False), (3, True)] and idx == 4
    # in order: reads every pair, no drop, answer is the first number
    ev2, idx2 = trace_drop([5, 8, 12, 16])
    assert ev2 == [(0, False), (1, False), (2, False)] and idx2 == 0


def test_drop_costs_up_to_n():
    # worst case for the drop walk: the smallest number is last, so it reads every pair
    base = list(range(100))
    nums = rotate(base, 1)            # [99, 0, 1, ...]: drop is first
    assert len(trace_drop(nums)[0]) == 1
    nums = rotate(base, 99)           # [1, 2, ..., 99, 0]: drop is last
    assert len(trace_drop(nums)[0]) == 99


def test_binary_loop_count_is_logarithmic():
    import math
    rng = random.Random(1)
    worst = 0
    for _ in range(300):
        n = rng.randint(1, 5000)
        base = sorted(rng.sample(range(-5000, 5001), n))
        events, _ = trace_binary(rotate(base, rng.randint(1, n)))
        assert len(events) <= math.ceil(math.log2(n)) if n > 1 else len(events) == 0
        worst = max(worst, len(events))
    assert worst <= 13
    base = list(range(5000))
    assert max(len(trace_binary(rotate(base, k))[0]) for k in range(1, 5001)) <= 13


def test_bug_version_is_really_wrong():
    assert find_min([14, 3, 6, 9]) == 3
    assert find_min_bug([14, 3, 6, 9]) == 14   # skipped the answer

import random

from solution import (find_turn, search, search_bug, search_plain, search_scan, search_two_pass,
                      trace_one, trace_piece, trace_plain, trace_scan, trace_turn)

RUNGS = [search_scan, search_two_pass, search]


def rotate_left(sorted_nums, k):
    """Left rotation by k, as in the statement: [k..n-1] then [0..k-1]."""
    return sorted_nums[k:] + sorted_nums[:k]


def check(nums, target, want):
    assert (nums.index(target) if target in nums else -1) == want
    for f in RUNGS:
        assert f(list(nums), target) == want, (f.__name__, nums, target)


def test_official_examples():
    check([4, 5, 6, 7, 0, 1, 2], 0, 4)
    check([4, 5, 6, 7, 0, 1, 2], 3, -1)
    check([1], 0, -1)


def test_rotate_matches_statement():
    assert rotate_left([0, 1, 2, 4, 5, 6, 7], 3) == [4, 5, 6, 7, 0, 1, 2]


NUMS = [16, 20, 24, 28, 32, 6, 9, 13]


def test_our_examples():
    base = [6, 9, 13, 16, 20, 24, 28, 32]
    assert NUMS == rotate_left(base, 3)
    for t, want in ((9, 6), (13, 7), (6, 5), (16, 0), (32, 4), (28, 3), (29, -1), (7, -1), (40, -1)):
        check(NUMS, t, want)
    check(base, 24, 5)                       # not turned at all
    check([4, 5, 6, 7, 0, 1, 2], 6, 2)


def test_edge_cases():
    check([7], 7, 0)
    check([7], 8, -1)
    check([2, 1], 1, 1)
    check([2, 1], 2, 0)
    check([1, 2], 2, 1)
    check([1, 2], 1, 0)
    check([6, 2], 2, 1)                  # the watch-out list
    check([6, 2], 6, 0)
    check([-3, -1, 4, -9, -7], -7, 4)
    check([-3, -1, 4, -9, -7], 0, -1)
    check([10000, -10000], -10000, 1)
    check([-10000, 10000], 10000, 1)
    check([3, 4, 5, 1, 2], 1, 3)
    check([5, 1, 2, 3, 4], 5, 0)
    check([2, 3, 4, 5, 1], 1, 4)
    check([2, 3, 4, 5, 1], 6, -1)
    check([2, 3, 4, 5, 1], 0, -1)


def test_every_rotation_every_target():
    for n in range(1, 14):
        base = list(range(-4, -4 + 3 * n, 3))
        for k in range(0, n):
            nums = rotate_left(base, k)
            for t in range(base[0] - 2, base[-1] + 3):
                check(nums, t, nums.index(t) if t in nums else -1)


def test_random_against_brute_force():
    rng = random.Random(33)
    for _ in range(3000):
        n = rng.randint(1, 40)
        base = sorted(rng.sample(range(-10000, 10001), n))
        nums = rotate_left(base, rng.randrange(n))
        t = rng.choice(nums) if rng.random() < 0.6 else rng.randint(-10000, 10000)
        check(nums, t, nums.index(t) if t in nums else -1)


def test_big_lists_and_look_count():
    rng = random.Random(5000)
    for _ in range(40):
        n = 5000
        base = sorted(rng.sample(range(-10000, 10001), n))
        nums = rotate_left(base, rng.randrange(n))
        for t in (rng.choice(nums), rng.randint(-10000, 10000)):
            want = nums.index(t) if t in nums else -1
            check(nums, t, want)
            steps, ans = trace_one(nums, t)
            assert ans == want and len(steps) <= 13
            events, turn = trace_turn(nums)
            assert nums[turn] == min(nums) and len(events) <= 13


def test_find_turn():
    assert find_turn(NUMS) == 5
    assert find_turn([5, 9, 13, 15]) == 0
    assert find_turn([9, 5]) == 1


def test_plain_halving_misses_a_target():
    # the shortcut is wrong on the turned list: 9 is at index 6 but halving walks left, away from it
    assert search_plain(NUMS, 9) == -1 and NUMS.index(9) == 6
    sorted_nums = [6, 9, 13, 16, 20, 24, 28, 32]
    for t in sorted_nums:
        assert search_plain(sorted_nums, t) == sorted_nums.index(t)
    wrong = 0
    rng = random.Random(1)
    for _ in range(1000):
        n = rng.randint(2, 12)
        base = sorted(rng.sample(range(100), n))
        nums = rotate_left(base, rng.randrange(1, n))
        t = rng.choice(nums)
        wrong += search_plain(nums, t) != nums.index(t)
    assert wrong > 100


def test_bug_example():
    assert search([6, 2], 2) == 1
    assert search_bug([6, 2], 2) == -1          # the strict test loses the target
    assert search_bug([6, 2], 6) == 0
    assert search_bug([4, 5, 6, 7, 0, 1, 2], 0) == 4   # it passes the official examples
    assert search_bug([4, 5, 6, 7, 0, 1, 2], 3) == -1


# ---------- the exact traces the figures show ----------

def test_trace_scan():
    seen, ans = trace_scan(NUMS, 9)
    assert seen == [0, 1, 2, 3, 4, 5, 6] and ans == 6          # seven looks
    seen, ans = trace_scan(NUMS, 29)
    assert seen == list(range(8)) and ans == -1


def test_trace_plain():
    steps, ans = trace_plain(NUMS, 9)
    assert steps == [(0, 3, 7), (0, 1, 2), (0, 0, 0)] and ans == -1   # walks left, away from index 6


def test_trace_turn():
    events, turn = trace_turn(NUMS)
    assert events == [(0, 3, 7, "right"), (4, 5, 7, "left"), (4, 4, 5, "right")] and turn == 5
    assert NUMS[turn] == 6


def test_trace_piece():
    # back piece nums[5..7] = 6 9 13: 6 <= 9 <= 13 picks it, and one look finds 9
    assert NUMS[5] <= 9 <= NUMS[-1]
    events, ans = trace_piece(NUMS, 9, 5, 7)
    assert events == [(5, 6, 7, "hit")] and ans == 6


def test_trace_one_found():
    steps, ans = trace_one(NUMS, 9)
    assert steps == [(0, 3, 7, "left", False), (4, 5, 7, "right", True), (6, 6, 7, None, None)] and ans == 6
    assert search_scan(NUMS, 9) == 6


def test_trace_one_missing():
    steps, ans = trace_one(NUMS, 29)
    assert steps == [(0, 3, 7, "left", False), (4, 5, 7, "right", False), (4, 4, 4, "left", False)] and ans == -1


def test_two_pass_look_count_bound():
    rng = random.Random(26)
    for _ in range(60):
        n = 5000
        base = sorted(rng.sample(range(-10000, 10001), n))
        nums = rotate_left(base, rng.randrange(n))
        t = rng.choice(nums) if rng.random() < 0.5 else rng.randint(-10000, 10000)
        events, turn = trace_turn(nums)
        if nums[turn] <= t <= nums[-1]:
            piece, _ = trace_piece(nums, t, turn, n - 1)
        else:
            piece, _ = trace_piece(nums, t, 0, turn - 1)
        assert len(events) + len(piece) <= 26

import bisect
import random
from binary_search import binary_search, first_at_least, search_rotated, trace_search, trace_first, trace_rotated

NUMS = [4, 9, 13, 17, 22, 28, 35, 41, 47, 53, 60]
DUPS = [2, 5, 7, 7, 7, 10, 12, 15, 19]
ROT = [40, 46, 51, 3, 8, 14, 19, 25, 33]


def test_examples():
    assert binary_search(NUMS, 35) == 6
    assert binary_search(NUMS, 36) == -1
    assert first_at_least(DUPS, 7) == 2
    assert first_at_least(DUPS, 8) == 5
    assert first_at_least(DUPS, 20) == 9
    assert search_rotated(ROT, 51) == 2
    assert search_rotated(ROT, 50) == -1


def test_edges():
    assert binary_search([], 1) == -1
    assert binary_search([5], 5) == 0
    assert binary_search([5], 4) == -1
    assert first_at_least([], 3) == 0
    assert first_at_least([5], 9) == 1
    assert first_at_least([5], 1) == 0
    assert search_rotated([], 1) == -1
    assert search_rotated([5], 5) == 0
    assert search_rotated([5, 1], 1) == 1
    assert search_rotated([5, 1], 5) == 0
    assert search_rotated([1, 5], 2) == -1


def test_search_random_against_brute():
    rng = random.Random(1)
    for _ in range(5000):
        nums = sorted(rng.randint(-30, 30) for _ in range(rng.randint(0, 15)))
        t = rng.randint(-35, 35)
        got = binary_search(nums, t)
        if t in nums:
            assert nums[got] == t
        else:
            assert got == -1


def test_first_random_against_brute_and_bisect():
    rng = random.Random(2)
    for _ in range(5000):
        nums = sorted(rng.randint(-10, 10) for _ in range(rng.randint(0, 15)))
        t = rng.randint(-12, 12)
        brute = next((i for i, v in enumerate(nums) if v >= t), len(nums))
        got = first_at_least(nums, t)
        assert got == brute == bisect.bisect_left(nums, t)


def test_rotated_random_against_brute():
    rng = random.Random(3)
    for _ in range(3000):
        n = rng.randint(0, 14)
        base = sorted(rng.sample(range(-40, 40), n))
        for k in range(max(n, 1)):          # every rotation offset, including none
            nums = base[k:] + base[:k]
            t = rng.choice(nums + [rng.randint(-45, 45)]) if nums else 0
            exp = nums.index(t) if t in nums else -1
            assert search_rotated(nums, t) == exp


def test_rotated_every_target():
    for n in range(0, 9):
        base = list(range(0, 3 * n, 3))
        for k in range(max(n, 1)):
            nums = base[k:] + base[:k]
            for t in range(-2, 3 * n + 2):
                exp = nums.index(t) if t in nums else -1
                assert search_rotated(nums, t) == exp


def test_traces_match_functions():
    rng = random.Random(4)
    for _ in range(2000):
        nums = sorted(rng.sample(range(0, 60), rng.randint(1, 12)))
        t = rng.randint(-2, 62)
        st = trace_search(nums, t)
        last_mid = st[-1][1]
        assert (nums[last_mid] == t) == (binary_search(nums, t) != -1)
        _, (lo, hi) = trace_first(nums, t)
        assert lo == hi == first_at_least(nums, t)
        k = rng.randrange(len(nums))
        rot = nums[k:] + nums[:k]
        rt = trace_rotated(rot, t)
        res = search_rotated(rot, t)
        assert (res != -1) == (bool(rt) and rt[-1][3] is None)


def test_card_traces():
    # The walk on "The walk" card: right, then left, then found, in three looks.
    assert trace_search(NUMS, 35) == [(0, 5, 10), (6, 8, 10), (6, 6, 7)]
    # The "first at or after" walk: the middle 7 is kept twice, then low steps past 5.
    assert trace_first(DUPS, 7) == ([(0, 4, 9), (0, 2, 4), (0, 1, 2)], (2, 2))
    # The rotated walk: right half sorted, then left half sorted, then found.
    assert trace_rotated(ROT, 51) == [(0, 4, 8, "right"), (0, 1, 3, "left"), (2, 2, 3, None)]
    # Linear scan on "The obvious way": 35 is the seventh number.
    assert NUMS.index(35) + 1 == 7


def test_worst_case_looks():
    # Wikipedia: at most floor(log2(n) + 1) looks. 100,000 numbers -> 17.
    import math
    assert math.floor(math.log2(100_000) + 1) == 17
    for n in range(1, 300):
        nums = list(range(n))
        worst = max(len(trace_search(nums, t)) for t in range(-1, n + 1))
        assert worst == math.floor(math.log2(n) + 1)

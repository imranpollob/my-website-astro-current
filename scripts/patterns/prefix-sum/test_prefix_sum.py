import random
from prefix_sum import build_prefix, range_sum, count_subarrays, build_prefix_2d, rect_sum

NUMS = [2, 4, 1, 5, 3, 6]
COUNT_NUMS, K = [3, 1, -1, 3, 2], 3
GRID = [[2, 1, 3, 1],
        [1, 4, 2, 2],
        [4, 2, 5, 1]]


def brute_count(nums, k):
    return sum(sum(nums[i:j + 1]) == k for i in range(len(nums)) for j in range(i, len(nums)))


def test_build_example():
    assert build_prefix(NUMS) == [0, 2, 6, 7, 12, 15, 21]


def test_range_example():
    p = build_prefix(NUMS)
    # numbers three to five (indices 2..4): fifteen minus six
    assert range_sum(p, 2, 4) == 9 == p[5] - p[2]
    # the walk's three questions
    assert range_sum(p, 1, 3) == 10 == 12 - 2
    assert range_sum(p, 2, 4) == 9 == 15 - 6
    assert range_sum(p, 0, 5) == 21 == 21 - 0


def test_edges():
    assert build_prefix([]) == [0]
    assert range_sum(build_prefix([7]), 0, 0) == 7
    assert count_subarrays([], 0) == 0
    assert count_subarrays([0, 0, 0], 0) == 6
    assert count_subarrays([5], 3) == 0
    assert rect_sum(build_prefix_2d([[9]]), 0, 0, 0, 0) == 9


def test_random_ranges():
    rng = random.Random(1)
    for _ in range(2000):
        nums = [rng.randint(-20, 20) for _ in range(rng.randint(1, 15))]
        p = build_prefix(nums)
        l = rng.randrange(len(nums))
        r = rng.randrange(l, len(nums))
        assert range_sum(p, l, r) == sum(nums[l:r + 1])


def test_count_example_trace():
    seen = {0: 1}
    total = count = 0
    steps = []
    for x in COUNT_NUMS:
        total += x
        found = seen.get(total - K, 0)
        count += found
        seen[total] = seen.get(total, 0) + 1
        steps.append((total, total - K, found, count))
    assert steps == [(3, 0, 1, 1), (4, 1, 0, 1), (3, 0, 1, 2), (6, 3, 2, 4), (8, 5, 0, 4)]
    assert count_subarrays(COUNT_NUMS, K) == 4 == brute_count(COUNT_NUMS, K)


def test_count_random_against_brute():
    rng = random.Random(2)
    for _ in range(3000):
        nums = [rng.randint(-5, 5) for _ in range(rng.randint(0, 12))]
        k = rng.randint(-8, 8)
        assert count_subarrays(nums, k) == brute_count(nums, k)


def test_2d_example():
    pre = build_prefix_2d(GRID)
    assert pre[3][3] == 24 and pre[1][3] == 6 and pre[3][1] == 7 and pre[1][1] == 2
    assert rect_sum(pre, 1, 1, 2, 2) == 13 == 24 - 6 - 7 + 2 == 4 + 2 + 2 + 5


def test_2d_random_against_brute():
    rng = random.Random(3)
    for _ in range(2000):
        rows, cols = rng.randint(1, 6), rng.randint(1, 6)
        g = [[rng.randint(-9, 9) for _ in range(cols)] for _ in range(rows)]
        pre = build_prefix_2d(g)
        r1 = rng.randrange(rows); r2 = rng.randrange(r1, rows)
        c1 = rng.randrange(cols); c2 = rng.randrange(c1, cols)
        exp = sum(g[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))
        assert rect_sum(pre, r1, c1, r2, c2) == exp


def test_slow_way_examples():
    # the obvious-way card adds each stretch again
    assert sum(NUMS[2:5]) == 1 + 5 + 3 == 9
    assert sum(NUMS[1:6]) == 4 + 1 + 5 + 3 + 6 == 19
    # stretches the counting walk finds
    found = [COUNT_NUMS[i:j + 1] for i in range(5) for j in range(i, 5) if sum(COUNT_NUMS[i:j + 1]) == K]
    assert found == [[3], [3, 1, -1], [1, -1, 3], [3]]


def test_variant_examples():
    # largest stretch sum: subtract the smallest earlier total
    nums = [2, -5, 3, 4, -1]
    p = build_prefix(nums)
    assert p == [0, 2, -3, 0, 4, 3]
    best = max(p[j] - min(p[:j]) for j in range(1, len(p)))
    assert best == 7 == 4 - (-3) == max(sum(nums[i:j + 1]) for i in range(5) for j in range(i, 5))
    # add 5 to positions two and three: mark the start and the spot after the end
    marks = [0, 5, 0, -5, 0]
    assert build_prefix(marks)[1:] == [0, 5, 5, 0, 0]
    # counting sort: running totals of the counts
    assert build_prefix([2, 1, 3])[1:] == [2, 3, 6]

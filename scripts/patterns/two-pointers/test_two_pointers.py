import random
from two_pointers import pair_sum, dedupe

def brute_pairs(nums, target):
    return any(nums[i] + nums[j] == target for i in range(len(nums)) for j in range(i + 1, len(nums)))

def test_example():
    assert pair_sum([1, 3, 4, 6, 8, 11], 10) == (2, 3)

def test_edges():
    assert pair_sum([], 5) is None
    assert pair_sum([5], 10) is None
    assert pair_sum([5, 5], 10) == (0, 1)

def test_random_against_brute():
    rng = random.Random(1)
    for _ in range(3000):
        nums = sorted(rng.randint(-20, 20) for _ in range(rng.randint(0, 12)))
        t = rng.randint(-40, 40)
        got = pair_sum(nums, t)
        assert (got is not None) == brute_pairs(nums, t)
        if got:
            i, j = got
            assert i < j and nums[i] + nums[j] == t

def test_dedupe():
    rng = random.Random(2)
    a = [1, 1, 2, 3, 3, 4]
    assert dedupe(a) == 4 and a[:4] == [1, 2, 3, 4]
    assert dedupe([]) == 0
    for _ in range(3000):
        nums = sorted(rng.randint(0, 6) for _ in range(rng.randint(0, 12)))
        exp = sorted(set(nums))
        k = dedupe(nums)
        assert nums[:k] == exp

def test_trace_steps():
    # the trace on the card: 5 comparisons for this example
    nums, t = [1, 3, 4, 6, 8, 11], 10
    l, r, steps = 0, 5, []
    while l < r:
        s = nums[l] + nums[r]; steps.append((nums[l], nums[r], s))
        if s == t: break
        if s < t: l += 1
        else: r -= 1
    assert steps == [(1, 11, 12), (1, 8, 9), (3, 8, 11), (3, 6, 9), (4, 6, 10)]

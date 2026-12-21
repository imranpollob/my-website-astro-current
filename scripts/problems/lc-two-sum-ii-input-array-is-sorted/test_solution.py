import random
from solution import brute, two_sum, trace

EX = [-4, 0, 2, 5, 9, 12]


def test_examples():
    cases = [([2, 7, 11, 15], 9, [1, 2]), ([2, 3, 4], 6, [1, 3]), ([-1, 0], -1, [1, 2]), (EX, 7, [3, 4]), ([3, 3], 6, [1, 2]), ([-8, -3, 4], -11, [1, 2])]
    for nums, target, answer in cases:
        assert brute(nums, target) == answer
        assert two_sum(nums, target) == answer


def test_trace():
    assert trace(EX, 7) == [(0, 5, 8), (0, 4, 5), (1, 4, 9), (1, 3, 5), (2, 3, 7)]


def test_random_unique_solutions():
    rng = random.Random(167)
    checked = 0
    while checked < 2000:
        nums = sorted(rng.choices(range(-20, 21), k=rng.randint(2, 15)))
        i, j = sorted(rng.sample(range(len(nums)), 2))
        target = nums[i] + nums[j]
        matches = [(a, b) for a in range(len(nums)) for b in range(a + 1, len(nums)) if nums[a] + nums[b] == target]
        if len(matches) != 1:
            continue
        assert two_sum(nums, target) == brute(nums, target) == [i + 1, j + 1]
        checked += 1

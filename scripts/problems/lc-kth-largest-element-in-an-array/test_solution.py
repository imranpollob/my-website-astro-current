import random

import pytest

import solution as s

RUNGS = [s.kth_largest_sort, s.kth_largest_heap, s.kth_largest_select]
WALK, K, PICKS = [5, 12, 3, 9, 14, 7, 9, 2], 4, [5, 12, 9]


def brute(nums, k):
    """Take the largest out k times."""
    left = list(nums)
    for _ in range(k - 1):
        left.remove(max(left))
    return max(left)


def picking(values):
    it = iter(values)

    def choose(nums):
        v = next(it)
        assert v in nums
        return v

    return choose


@pytest.mark.parametrize("fn", RUNGS)
@pytest.mark.parametrize("nums,k,want", [
    ([3, 2, 1, 5, 6, 4], 2, 5),                  # official example 1
    ([3, 2, 3, 1, 2, 4, 5, 5, 6], 4, 4),         # official example 2
    (WALK, K, 9),                                # the walk
    (WALK, 1, 14),                               # k = 1
    (WALK, len(WALK), 2),                        # k = n
    ([-5], 1, -5),                               # one number
    ([-1, -7, -3, -3], 2, -3),                   # negatives
    ([4, 4, 4], 2, 4),                           # all equal
    ([10000, -10000], 2, -10000),                # value limits
])
def test_cases(fn, nums, k, want):
    before = list(nums)
    assert fn(nums, k) == want == brute(nums, k)
    assert nums == before                        # the input is not changed


def test_random():
    rng = random.Random(215)
    random.seed(215)
    for _ in range(3000):
        n = rng.randint(1, 14)
        hi = rng.choice([2, 6, 10000])
        nums = [rng.randint(-hi, hi) for _ in range(n)]
        k = rng.randint(1, n)
        want = brute(nums, k)
        for fn in RUNGS:
            assert fn(nums, k) == want, (fn.__name__, nums, k)


def test_duplicates_count():
    assert sorted(set(WALK), reverse=True)[K - 1] == 7 != s.kth_largest_sort(WALK, K)
    assert sorted(WALK, reverse=True) == [14, 12, 9, 9, 7, 5, 3, 2]


def test_heap_walk_trace():
    ev = s.trace_heap(WALK, K)
    assert [(x, a, out) for x, a, out, _ in ev] == [
        (5, "push", None), (12, "push", None), (3, "push", None), (9, "push", None),
        (14, "replace", 3), (7, "replace", 5), (9, "replace", 7), (2, "skip", None)]
    assert ev[3][3] == [3, 9, 5, 12]
    assert ev[4][3] == [5, 9, 14, 12]
    assert ev[5][3] == [7, 9, 14, 12]
    assert ev[6][3] == ev[7][3] == [9, 9, 14, 12]


def test_select_walk_trace(monkeypatch):
    rounds = s.trace_select(WALK, K, picking(PICKS))
    assert rounds == [
        (WALK, 4, 5, [12, 9, 14, 7, 9], 1, [3, 2], "bigger"),
        ([12, 9, 14, 7, 9], 4, 12, [14], 1, [9, 7, 9], "smaller"),
        ([9, 7, 9], 2, 9, [], 2, [7], "equal")]
    # the real function, fed the same picks, ends on the same answer
    monkeypatch.setattr(s.random, "choice", picking(PICKS))
    assert s.kth_largest_select(WALK, K) == 9


def test_forgetting_to_reduce_k(monkeypatch):
    # same first picks, but k stays 4 while only three numbers are left
    picks = iter([5, 12, 9, 7])
    seen = []

    def choose(nums):
        seen.append(list(nums))
        return next(picks) if nums else nums[0]

    monkeypatch.setattr(s.random, "choice", choose)
    with pytest.raises(IndexError):              # it runs out of numbers to pick from
        s.kth_largest_keeps_k(WALK, K)
    assert seen[2] == [9, 7, 9] and seen[-1] == [] and len(seen[2]) < K


def test_first_pick_on_sorted_input():
    nums = [2, 3, 5, 7, 9]
    rounds = s.trace_select(nums, 1, s.first_pick)
    assert [r[0] for r in rounds] == [[2, 3, 5, 7, 9], [3, 5, 7, 9], [5, 7, 9], [7, 9], [9]]
    n = 2000
    rounds = s.trace_select(list(range(n)), 1, s.first_pick)
    assert len(rounds) == n and sum(len(r[0]) for r in rounds) == n * (n + 1) // 2
    assert 100_000 * 100_001 // 2 > 5_000_000_000


@pytest.mark.parametrize("nums", [[7] * 100_000, list(range(100_000)), list(range(100_000, 0, -1))])
def test_hard_inputs_at_the_limit(nums):
    random.seed(5)
    assert s.kth_largest_select(nums, 50_000) == sorted(nums, reverse=True)[49_999]
    assert len(s.trace_select(nums, 50_000)) < 100


def measured():
    """Average comparisons at n = 100,000, k = 50,000, over fixed random inputs."""
    rng = random.Random(1)
    random.seed(1)
    totals = {"sort": 0, "heap": 0, "select": 0}
    trials = 5
    for _ in range(trials):
        values = [rng.randint(-10_000, 10_000) for _ in range(100_000)]
        totals["sort"] += s.comparisons(s.kth_largest_sort, values, 50_000)
        totals["heap"] += s.comparisons(s.kth_largest_heap, values, 50_000)
        for _ in range(8):
            totals["select"] += s.comparisons(s.kth_largest_select, values, 50_000) / 8
    return {name: t / trials for name, t in totals.items()}


def test_cost_card_numbers():
    m = measured()
    assert 1_450_000 < m["sort"] < 1_600_000     # "about 1,500,000"
    assert 700_000 < m["heap"] < 800_000         # "about 740,000"
    assert 580_000 < m["select"] < 700_000       # "about 640,000"
    rng = random.Random(1)
    values = [rng.randint(-10_000, 10_000) for _ in range(100_000)]
    assert 95_000 < s.comparisons(s.kth_largest_heap, values, 10) < 110_000   # "about 100,000"

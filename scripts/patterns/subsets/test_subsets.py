import random
from itertools import combinations
from subsets import subsets, subsets_with_dups


def brute(nums):
    # every pick of positions, as sorted tuples, repeats removed
    out = set()
    for r in range(len(nums) + 1):
        for c in combinations(range(len(nums)), r):
            out.add(tuple(sorted(nums[i] for i in c)))
    return out


def as_set(lists):
    return {tuple(sorted(s)) for s in lists}


def test_example():
    assert subsets([2, 5, 8]) == [[], [2], [5], [2, 5], [8], [2, 8], [5, 8], [2, 5, 8]]


def test_example_dups():
    assert subsets_with_dups([5, 2, 5]) == [[], [2], [5], [2, 5], [5, 5], [2, 5, 5]]


def test_naive_on_dups_repeats():
    # the "copy everything" walk on [2, 5, 5] makes 8 lists, two of them repeats
    got = subsets([2, 5, 5])
    assert got == [[], [2], [5], [2, 5], [5], [2, 5], [5, 5], [2, 5, 5]]
    assert len(got) == 8 and len(as_set(got)) == 6


def test_trace_levels():
    # the list after each number, as the walk animation shows it
    levels, seen = [[[]]], []
    for k in range(1, 4):
        levels.append(subsets([2, 5, 8][:k]))
    assert [len(l) for l in levels] == [1, 2, 4, 8]
    for a, b in zip(levels, levels[1:]):
        assert b[:len(a)] == a  # old subsets stay, in place
    dl = [subsets_with_dups([2, 5, 5][:k]) for k in range(4)]
    assert dl == [[[]], [[], [2]], [[], [2], [5], [2, 5]], [[], [2], [5], [2, 5], [5, 5], [2, 5, 5]]]


def test_edges():
    assert subsets([]) == [[]]
    assert subsets_with_dups([]) == [[]]
    assert subsets([7]) == [[], [7]]
    assert subsets_with_dups([4, 4, 4]) == [[], [4], [4, 4], [4, 4, 4]]
    assert subsets_with_dups([3, 1, 3, 1]) == [[], [1], [1, 1], [3], [1, 3], [1, 1, 3], [3, 3], [1, 3, 3], [1, 1, 3, 3]]
    a = [5, 2, 5]
    subsets_with_dups(a)
    assert a == [5, 2, 5]  # input not changed


def test_random_distinct():
    rng = random.Random(1)
    for _ in range(2000):
        nums = rng.sample(range(-20, 20), rng.randint(0, 8))
        got = subsets(nums)
        assert len(got) == 2 ** len(nums)
        assert len(as_set(got)) == len(got)
        assert as_set(got) == brute(nums)


def test_random_dups():
    rng = random.Random(2)
    for _ in range(3000):
        nums = [rng.randint(0, 4) for _ in range(rng.randint(0, 9))]
        got = subsets_with_dups(nums)
        assert len(as_set(got)) == len(got)  # no repeats
        assert as_set(got) == brute(nums)
        assert all(s == sorted(s) for s in got)

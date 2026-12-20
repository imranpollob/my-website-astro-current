import random
from collections import Counter
from cyclic_sort import find_error, missing_number, place_trace

EXAMPLE = [2, 3, 6, 5, 2, 1]
SECOND = [4, 0, 3, 1]


def brute_error(nums):
    c = Counter(nums)
    rep = [v for v in c if c[v] == 2]
    miss = [k for k in range(1, len(nums) + 1) if c[k] == 0]
    return rep[0], miss[0]


def counted(nums):
    """find_error's placement loop, counting swaps and loop rounds."""
    a, i, swaps, rounds = list(nums), 0, 0, 0
    while i < len(a):
        rounds += 1
        j = a[i] - 1
        if a[i] != a[j]:
            a[i], a[j] = a[j], a[i]
            swaps += 1
        else:
            i += 1
    return a, swaps, rounds


def test_example():
    assert find_error(list(EXAMPLE)) == (2, 4)


def test_example_trace():
    ev, a = place_trace(EXAMPLE)
    assert ev == [("swap", 0, 1), ("swap", 0, 2), ("swap", 0, 5), ("step", 0, 1),
                  ("step", 1, 2), ("step", 2, 3), ("swap", 3, 4), ("step", 3, 2),
                  ("step", 4, 5), ("step", 5, 6)]
    assert a == [1, 2, 3, 2, 5, 6]


def test_example_states():
    # the states the figures show, one per swap
    a, states = list(EXAMPLE), []
    for kind, i, j in [e for e in place_trace(EXAMPLE)[0] if e[0] == "swap"]:
        a[i], a[j] = a[j], a[i]
        states.append(list(a))
    assert states == [[3, 2, 6, 5, 2, 1], [6, 2, 3, 5, 2, 1], [1, 2, 3, 5, 2, 6], [1, 2, 3, 2, 5, 6]]


def test_edges():
    assert find_error([1, 1]) == (1, 2)
    assert find_error([2, 2]) == (2, 1)
    assert find_error([1, 2, 3]) is None
    assert find_error([]) is None


def test_random_against_brute():
    rng = random.Random(6)
    for _ in range(3000):
        n = rng.randint(2, 12)
        nums = list(range(1, n + 1))
        miss = rng.randint(1, n)
        rep = rng.choice([k for k in nums if k != miss])
        nums[nums.index(miss)] = rep
        rng.shuffle(nums)
        assert find_error(list(nums)) == brute_error(nums)


def test_any_duplicates_sorts_and_is_linear():
    # arbitrary values in 1..n, any number of repeats
    rng = random.Random(7)
    for _ in range(3000):
        n = rng.randint(1, 14)
        nums = [rng.randint(1, n) for _ in range(n)]
        a, swaps, rounds = counted(nums)
        present = set(nums)
        for k in range(1, n + 1):
            assert (a[k - 1] == k) == (k in present)
        assert sorted(a) == sorted(nums)
        assert swaps <= n - 1 and rounds <= 2 * n - 1
    # a full permutation also needs at most n - 1 swaps
    for _ in range(2000):
        n = rng.randint(1, 14)
        p = list(range(1, n + 1)); rng.shuffle(p)
        a, swaps, rounds = counted(p)
        assert a == list(range(1, n + 1)) and swaps <= n - 1


def test_missing_number():
    assert missing_number(list(SECOND)) == 2
    assert missing_number([0]) == 1
    assert missing_number([1]) == 0
    assert missing_number([]) == 0
    rng = random.Random(8)
    for _ in range(3000):
        n = rng.randint(0, 14)
        full = list(range(n + 1))
        miss = full.pop(rng.randrange(n + 1))
        rng.shuffle(full)
        assert missing_number(list(full)) == miss


def test_second_trace():
    ev, a = place_trace(SECOND, base=0)
    assert ev == [("step", 0, 4), ("swap", 1, 0), ("step", 1, 4), ("swap", 2, 3),
                  ("swap", 2, 1), ("step", 2, 4), ("step", 3, 3)]
    assert a == [0, 1, 4, 3]

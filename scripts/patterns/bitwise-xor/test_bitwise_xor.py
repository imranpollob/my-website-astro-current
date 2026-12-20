import random
from collections import Counter
from bitwise_xor import single_number, missing_number, xor_swap

EXAMPLE = [3, 6, 3, 5, 6]      # the walk: 5 is alone
MISSING = [5, 2, 6, 1, 3]      # one to six, 4 is missing


def brute_single(nums):
    c = Counter(nums)
    return [v for v in c if c[v] % 2 == 1][0]


def test_example():
    assert single_number(EXAMPLE) == 5


def test_edges_single():
    assert single_number([7]) == 7
    assert single_number([0, 4, 4]) == 0
    assert single_number([-3, 2, -3]) == 2
    assert single_number([-9, 1, 1]) == -9


def test_random_single():
    rng = random.Random(1)
    for _ in range(3000):
        pool = rng.sample(range(-50, 200), rng.randint(1, 10))
        single, pairs = pool[0], pool[1:]
        nums = [single] + pairs + pairs
        rng.shuffle(nums)
        assert single_number(nums) == single == brute_single(nums)


def test_missing():
    assert missing_number(MISSING) == 4
    assert missing_number([]) == 1
    assert missing_number([2, 3, 4]) == 1
    assert missing_number([1, 2, 3]) == 4
    rng = random.Random(2)
    for _ in range(3000):
        n = rng.randint(1, 40)
        gone = rng.randint(1, n)
        nums = [k for k in range(1, n + 1) if k != gone]
        rng.shuffle(nums)
        assert missing_number(nums) == gone == (set(range(1, n + 1)) - set(nums)).pop()


def test_swap():
    assert xor_swap(6, 3) == (3, 6)
    assert xor_swap(4, 4) == (4, 4)
    assert xor_swap(0, 9) == (9, 0)
    rng = random.Random(3)
    for _ in range(2000):
        a, b = rng.randint(-1000, 1000), rng.randint(-1000, 1000)
        assert xor_swap(a, b) == (b, a)


def test_laws():
    rng = random.Random(4)
    for _ in range(2000):
        a, b, c = (rng.randint(-500, 500) for _ in range(3))
        assert a ^ a == 0 and a ^ 0 == a
        assert a ^ b == b ^ a and (a ^ b) ^ c == a ^ (b ^ c)


def test_figure_numbers():
    # the column card: six xor three is five, bit by bit
    assert format(6, "03b") == "110" and format(3, "03b") == "011" and 6 ^ 3 == 5
    assert 6 ^ 6 == 0 and 5 ^ 0 == 5


def test_trace_walk():
    # the walk card: the running value after each number
    acc, seen = 0, []
    for num in EXAMPLE:
        acc ^= num
        seen.append(acc)
    assert seen == [3, 5, 6, 3, 5]


def test_trace_columns():
    # the column card: count the ones in each column; odd counts give the answer's ones
    counts = [sum((num >> b) & 1 for num in EXAMPLE) for b in (2, 1, 0)]
    assert counts == [3, 4, 3]
    assert [c % 2 for c in counts] == [1, 0, 1] and format(5, "03b") == "101"


def test_trace_missing():
    # the second walk: each list number meets its twin in one to six
    acc = 0
    for k in range(1, 7):
        acc ^= k
    assert acc == 7
    for num in MISSING:
        acc ^= num
    assert acc == 4


def test_trace_swap():
    x, y = 6, 3
    x ^= y
    assert (x, y) == (5, 3)
    y ^= x
    assert (x, y) == (5, 6)
    x ^= y
    assert (x, y) == (3, 6)

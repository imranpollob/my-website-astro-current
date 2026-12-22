import random
from itertools import combinations

from solution import (decide_calls, decide_trace, order_count, order_trace, subsets, subsets_bits,
                      subsets_every_order, subsets_loop, subsets_no_copy)

RUNGS = [subsets_every_order, subsets, subsets_loop, subsets_bits]


def norm(answer):
    return sorted(tuple(sorted(s)) for s in answer)


def oracle(nums):
    return norm(c for r in range(len(nums) + 1) for c in combinations(nums, r))


def check(nums):
    want = oracle(nums)
    for f in RUNGS:
        got = f(list(nums))
        assert norm(got) == want, (f.__name__, nums)
        assert len(got) == 2 ** len(nums) == len(set(norm(got)))


def test_official_examples():
    assert norm(oracle([1, 2, 3])) == norm([[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]])
    check([1, 2, 3])
    check([0])
    for f in RUNGS:
        assert norm(f([0])) == [(), (0,)]


def test_own_examples_and_edges():
    for nums in ([4, 7, 9], [4, 7], [4], [-10, 10], [-3, 0, 5], [9, 7, 4]):
        check(nums)


def test_random():
    rng = random.Random(78)
    for _ in range(1500):
        check(rng.sample(range(-10, 11), rng.randint(1, 7)))


def test_largest_input():
    rng = random.Random(10)
    for _ in range(20):
        nums = rng.sample(range(-10, 11), 10)
        want = oracle(nums)
        for f in (subsets, subsets_loop, subsets_bits):
            assert norm(f(nums)) == want
    assert norm(subsets_every_order(list(range(10)))) == oracle(list(range(10)))


def test_order_trace_shown():
    built = order_trace([4, 7, 9])
    assert [p for p, _ in built] == [
        (), (4,), (4, 7), (4, 7, 9), (4, 9), (4, 9, 7),
        (7,), (7, 4), (7, 4, 9), (7, 9), (7, 9, 4),
        (9,), (9, 4), (9, 4, 7), (9, 7), (9, 7, 4)]
    assert len(built) == 16 and sum(new for _, new in built) == 8
    assert [p for p, new in built if new] == [tuple(s) for s in subsets_every_order([4, 7, 9])]
    assert sum(sorted(p) == [4, 7, 9] for p, _ in built) == 6


def test_walk_trace_shown():
    assert subsets([4, 7, 9]) == [[4, 7, 9], [4, 7], [4, 9], [4], [7, 9], [7], [9], []]
    steps = decide_trace([4, 7, 9])
    assert [p for k, _, p in steps if k == "save"] == [tuple(s) for s in subsets([4, 7, 9])]
    assert [k for k, _, _ in steps[:8]] == ["in", "in", "in", "save", "undo", "out", "save", "undo"]


def test_bits_shown():
    out = subsets_bits([4, 7, 9])
    assert out == [[], [9], [7], [7, 9], [4], [4, 9], [4, 7], [4, 7, 9]]
    assert out[0b101] == [4, 9]


def test_loop_shown():
    assert subsets_loop([4, 7, 9]) == [[], [4], [7], [4, 7], [9], [4, 9], [7, 9], [4, 7, 9]]


def test_no_copy_bug():
    assert subsets_no_copy([4, 7, 9]) == [[]] * 8


def test_cost_numbers():
    assert order_count(3) == 16 == len(order_trace([4, 7, 9]))
    assert order_count(10) == 9_864_101
    assert decide_calls(10) == 2_047
    assert len(subsets(list(range(10)))) == 1_024

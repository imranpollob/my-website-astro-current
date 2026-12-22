import itertools
import random
from collections import Counter

import pytest

from solution import (can_partition, can_partition_bits, can_partition_greedy, can_partition_memo,
                      can_partition_plain, low_to_high, memo_trace, plain_calls_all_twos, row_checks,
                      row_trace, search_trace)

RUNGS = [can_partition_plain, can_partition_memo, can_partition, can_partition_bits]
FAST = [can_partition_memo, can_partition, can_partition_bits]
MAIN = [3, 5, 3, 4, 5]
NONE = [3, 3, 3, 3, 4]


def brute(nums):
    """Independent check: try every group of numbers."""
    total = sum(nums)
    return any(2 * sum(c) == total
               for r in range(len(nums) + 1) for c in itertools.combinations(nums, r))


def check(nums, want):
    assert brute(nums) is want
    for f in RUNGS:
        assert f(list(nums)) is want, (f.__name__, nums)


# ---------- official examples ----------
@pytest.mark.parametrize("nums, want", [([1, 5, 11, 5], True), ([1, 2, 3, 5], False)])
def test_official(nums, want):
    check(nums, want)


# ---------- our examples ----------
def test_main_example():
    check(MAIN, True)
    assert sum(MAIN) == 20 and 5 + 5 == 3 + 3 + 4 == 10


def test_no_split_with_even_total():
    check(NONE, False)
    assert sum(NONE) == 16
    assert 8 not in {sum(c) for r in range(6) for c in itertools.combinations(NONE, r)}
    assert 3 + 3 == 6 and 3 + 4 == 7 and 3 + 3 + 3 == 9


# ---------- edge cases ----------
@pytest.mark.parametrize("nums, want", [
    ([1], False), ([2], False), ([100], False), ([1, 1], True), ([1, 2], False),
    ([100, 1], False), ([2, 6], False), ([4, 4, 4], False), ([2, 2, 2], False),
    ([1, 1, 1, 1], True), ([1, 2, 5], False), ([1, 1, 2], True), ([23], False),
])
def test_edges(nums, want):
    check(nums, want)


def test_max_size():
    for f in FAST:
        assert f([100] * 200) is True
        assert f([100] * 199) is False              # odd count of 100s: half is not a multiple
        assert f([100] * 199 + [99]) is False       # odd total
        assert f([1] * 199 + [99]) is True
    assert 200 * 100 == 20_000


# ---------- the shortcut card ----------
def test_greedy_card():
    # biggest first: 5 | 5, then 4 joins the first (9), 3 the second (8), 3 the second (11)
    groups, seen = [0, 0], []
    for x in sorted(MAIN, reverse=True):
        groups[groups.index(min(groups))] += x
        seen.append(tuple(groups))
    assert seen == [(5, 0), (5, 5), (9, 5), (9, 8), (9, 11)]
    assert can_partition_greedy(MAIN) is False and can_partition(MAIN) is True


# ---------- the traces the walks show ----------
def test_search_walk():
    calls = [(i, need) for i, need, _ in search_trace(MAIN)]
    assert calls == [(0, 10), (1, 7), (2, 2), (3, -1), (3, 2), (4, -2), (4, 2), (5, -3), (5, 2),
                     (2, 7), (3, 4), (4, 0)]
    assert search_trace(MAIN)[-1][2] == (3, 3, 4)


def test_repeat_card():
    seen = Counter((i, need) for i, need, _ in search_trace(NONE))
    assert seen[2, 5] == 2                      # one 3 taken, two numbers decided
    picks = [p for i, need, p in search_trace(NONE) if (i, need) == (2, 5)]
    assert picks == [(3,), (3,)]
    assert sum(seen.values()) == 51
    assert plain_calls_all_twos(31) == 2_748_564_037


def test_all_twos_count():
    for n in (1, 3, 5, 11, 15, 21):
        assert plain_calls_all_twos(n) == len(search_trace([2] * n))
        assert not can_partition([2] * n)


def test_memo_walk():
    calls = memo_trace(NONE)
    assert len(calls) == 25 and sum(hit for *_, hit in calls) == 5
    hits = [(i, need) for i, need, hit in calls if hit]
    assert hits == [(3, 2), (4, 2), (2, 5), (3, 5), (4, 5)]
    # the card's order: left side of the tree first, then need 5 is answered from memory
    order = [(i, need) for i, need, _ in calls]
    assert order[:3] == [(0, 8), (1, 5), (2, 2)]
    assert order.index((2, 5)) < order.index((1, 8))
    assert calls[order.index((1, 8)) + 1] == (2, 5, True)


def test_row_walk():
    assert row_trace(MAIN) == [
        (3, [3], [0, 3]),
        (5, [5, 8], [0, 3, 5, 8]),
        (3, [6], [0, 3, 5, 6, 8]),
        (4, [4, 7, 9, 10], [0, 3, 4, 5, 6, 7, 8, 9, 10]),
    ]


def test_bits_walk():
    bits = 1
    rows = []
    for x in MAIN[:4]:
        shifted = bits << x
        bits |= shifted
        rows.append([s for s in range(11) if bits >> s & 1])
    assert rows == [r for _, _, r in row_trace(MAIN)]


def test_low_to_high_bug():
    assert low_to_high([2, 6]) is True and can_partition([2, 6]) is False
    assert sum([2, 6]) // 2 == 4


def test_cost_numbers():
    assert len(str(2 ** 200)) == 61
    assert 200 * 10_000 == 2_000_000
    assert row_checks([2] * 31) == 930
    assert row_checks([100] * 200) == 200 * 9901


# ---------- random ----------
def test_random_against_brute():
    rng = random.Random(416)
    yes = even_no = greedy_wrong = 0
    for _ in range(3000):
        n = rng.randint(1, 11)
        top = rng.choice([3, 8, 20, 100])
        nums = [rng.randint(1, top) for _ in range(n)]
        want = brute(nums)
        for f in RUNGS:
            assert f(list(nums)) is want, (f.__name__, nums)
        yes += want
        even_no += not want and sum(nums) % 2 == 0
        greedy_wrong += can_partition_greedy(nums) != want
    assert yes > 600 and even_no > 300 and greedy_wrong > 100

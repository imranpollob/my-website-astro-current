import math
import random
from collections import Counter
from functools import lru_cache
from itertools import combinations

import pytest

from solution import (can_group_every_run, can_group_from_list, count_steps,
                      count_trace, every_run_trace, hand_order_shortcut,
                      is_n_straight_hand, list_moves, list_trace)

RUNGS = [can_group_every_run, can_group_from_list, is_n_straight_hand]

MAIN = [9, 3, 2, 4, 8, 3, 2, 4, 10, 3, 5, 4]     # cover, problem, both walks
GAP = [4, 5, 6, 7, 8, 10]                        # no nine
SEARCH = [5, 4, 8, 3, 7, 6]                      # the obvious way's walk
FEW = [6, 6, 7, 8, 8, 9]                         # too few sevens
ORDER = [8, 6, 7]                                # the Watch out card
# eight easy groups and three cards that never fit
HARD = [10 * g + i for g in range(1, 9) for i in range(3)] + [90, 91, 93]


def oracle(hand, size):
    """Independent check: build groups from any combination of cards. It does
    not assume that the lowest card goes first."""
    @lru_cache(maxsize=None)
    def best(cards):
        if not cards:
            return True
        first, rest = cards[-1], cards[:-1]
        if len(cards) < size:
            return False
        for picks in combinations(range(len(rest)), size - 1):
            group = sorted([rest[i] for i in picks] + [first])
            if all(b == a + 1 for a, b in zip(group, group[1:])):
                if best(tuple(c for i, c in enumerate(rest) if i not in picks)):
                    return True
        return False

    return best(tuple(hand))


@pytest.mark.parametrize("hand,size,want", [
    # official examples
    ([1, 2, 3, 6, 2, 3, 4, 7, 8], 3, True),
    ([1, 2, 3, 4, 5], 4, False),
    # the short's examples
    (MAIN, 3, True), (GAP, 3, False), (SEARCH, 3, True), (FEW, 3, False),
    (ORDER, 3, True),
    # edges
    ([7], 1, True), ([5, 5, 5], 1, True), ([3, 1, 2], 1, True),
    ([0, 1], 2, True), ([0, 2], 2, False), ([4, 4], 2, False),
    ([1, 2, 3, 4], 3, False), ([2, 1], 2, True),
    ([10**9, 10**9 - 1, 10**9 - 2], 3, True),
    ([0, 10**9], 2, False), ([0, 10**9], 1, True),
    ([3, 3, 4, 4, 5, 5], 3, True), ([1, 1, 2, 2, 3, 3], 2, False),
])
def test_fixed(hand, size, want):
    assert oracle(hand, size) == want
    for rung in RUNGS:
        assert rung(list(hand), size) == want, rung.__name__


def test_hand_is_not_changed():
    for rung in RUNGS:
        hand = list(MAIN)
        rung(hand, 3)
        assert hand == MAIN


def test_random():
    rng = random.Random(846)
    yes = 0
    for case in range(4000):
        size = rng.randint(1, 4)
        if case % 2:   # built from real groups, sometimes nudged
            hand = [s + i for s in (rng.randint(0, 6) for _ in range(rng.randint(1, 3)))
                    for i in range(size)]
            if rng.random() < 0.3:
                hand[rng.randrange(len(hand))] += rng.choice((-1, 1))
                hand = [max(0, c) for c in hand]
        else:
            hand = [rng.randint(0, 7) for _ in range(rng.randint(1, 10))]
        rng.shuffle(hand)
        want = oracle(hand, size)
        yes += want
        for rung in RUNGS:
            assert rung(list(hand), size) == want, (rung.__name__, hand, size)
    assert 1000 < yes < 3000, yes


def test_search_walk():
    assert every_run_trace(SEARCH, 3) == [
        (5, [3, 4, 8], False), (4, [3, 7, 8], False), (3, [6, 7, 8], True)]


def test_search_cost():
    stats = {"calls": 0, "states": set()}
    assert len(HARD) == 27
    assert not can_group_every_run(HARD, 3, stats)
    assert stats["calls"] == sum(math.perm(8, j) for j in range(9)) == 109_601
    assert len(stats["states"]) == 2 ** 8 == 256
    assert not can_group_from_list(HARD, 3) and not is_n_straight_hand(HARD, 3)


def test_list_walk():
    assert list_trace(MAIN, 3) == [
        ([2, 3, 4], [2, 3, 3, 4, 4, 5, 8, 9, 10]),
        ([2, 3, 4], [3, 4, 5, 8, 9, 10]),
        ([3, 4, 5], [8, 9, 10]),
        ([8, 9, 10], []),
    ]


def test_count_walk():
    assert Counter(MAIN) == {2: 2, 3: 3, 4: 3, 5: 1, 8: 1, 9: 1, 10: 1}
    trace = count_trace(MAIN, 3)
    assert [(low, need) for low, need, _ in trace] == [
        (2, 2), (3, 1), (4, 0), (5, 0), (8, 1), (9, 0), (10, 0)]
    assert trace[0][2] == {2: 0, 3: 1, 4: 1, 5: 1, 8: 1, 9: 1, 10: 1}
    assert trace[1][2] == {2: 0, 3: 0, 4: 0, 5: 0, 8: 1, 9: 1, 10: 1}
    assert set(trace[-1][2].values()) == {0}
    assert count_trace(FEW, 3) == [(6, 2, None)]
    assert Counter(FEW)[7] == 1


def test_why_it_works():
    # the only group of three that can hold the lowest card of MAIN
    cards = set(MAIN)
    holding = [s for s in (0, 1, 2) if all(v in cards for v in range(s, s + 3))]
    assert holding == [2]


def test_shortcut_is_wrong():
    assert hand_order_shortcut(ORDER, 3) is False
    assert is_n_straight_hand(ORDER, 3) is True


def test_cost_at_the_limit():
    cards = list(range(10_000))
    assert list_moves(cards, 5) == 49_995_000
    assert count_steps(cards, 5) == 10_000
    assert is_n_straight_hand(cards, 5) and can_group_from_list(cards, 5)
    # reading + a comparison sort's bound + taking from counts
    assert 150_000 < 10_000 + 10_000 * math.log2(10_000) + 10_000 < 155_000


def test_inner_loop_takes_at_most_n_steps():
    rng = random.Random(1)
    for _ in range(2000):
        hand = [rng.randint(0, 9) for _ in range(rng.randint(1, 30))]
        size = rng.randint(1, 6)
        assert count_steps(hand, size) <= len(hand)

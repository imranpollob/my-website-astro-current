import itertools
import random

import pytest

from solution import (comparisons_heap, comparisons_sort, heap_turns, last_stone_weight,
                      last_stone_weight_no_check, last_stone_weight_sort, sample_pile, sort_turns)

RUNGS = [last_stone_weight_sort, last_stone_weight]


def brute(stones):
    """Independent check: scan for the two heaviest by hand, no sorting and no heap."""
    pile = list(stones)
    while len(pile) > 1:
        i = max(range(len(pile)), key=pile.__getitem__)
        y = pile.pop(i)
        j = max(range(len(pile)), key=pile.__getitem__)
        x = pile.pop(j)
        if y > x:
            pile.append(y - x)
    return sum(pile)


# ---------- the two official examples ----------
OFFICIAL = [([2, 7, 4, 1, 8, 1], 1), ([1], 1)]


@pytest.mark.parametrize("stones,want", OFFICIAL)
def test_official(stones, want):
    assert brute(stones) == want
    for f in RUNGS:
        assert f(stones) == want, f.__name__


# ---------- our examples ----------
STONES = [7, 14, 4, 9, 7, 6]


def test_our_examples():
    for stones, want in [(STONES, 3), ([8, 5, 3], 0)]:
        assert brute(stones) == want
        for f in RUNGS:
            assert f(stones) == want, f.__name__


@pytest.mark.parametrize("stones", [[5], [1000], [7, 7], [1, 1, 1], [1000] * 30, [1] * 29, [1000] + [1] * 29,
                                    list(range(1, 31)), [2, 2, 2, 2]])
def test_edges(stones):
    want = brute(stones)
    for f in RUNGS:
        assert f(stones) == want, (f.__name__, stones)


def test_all_small_piles():
    for n in range(1, 6):
        for stones in itertools.product(range(1, 7), repeat=n):
            want = brute(stones)
            assert last_stone_weight_sort(list(stones)) == want
            assert last_stone_weight(list(stones)) == want


def test_random():
    rng = random.Random(11)
    for _ in range(4000):
        hi = rng.choice([3, 10, 1000])
        stones = [rng.randint(1, hi) for _ in range(rng.randint(1, 30))]
        copy, want = list(stones), brute(stones)
        for f in RUNGS:
            assert f(stones) == want, (f.__name__, stones)
        assert stones == copy


# ---------- the traces the walks show ----------
def test_sort_trace():
    assert sort_turns(STONES) == [
        ([4, 6, 7, 7, 9, 14], 14, 9, 5, [4, 6, 7, 7, 5]),
        ([4, 5, 6, 7, 7], 7, 7, 0, [4, 5, 6]),
        ([4, 5, 6], 6, 5, 1, [4, 1]),
        ([1, 4], 4, 1, 3, [3]),
    ]


def test_heap_trace():
    first, turns = heap_turns(STONES)
    assert first == [14, 9, 6, 7, 7, 4]
    # y, heap after the first pop, x, heap after the second pop, leftover, heap after the push
    assert turns == [
        (14, [9, 7, 6, 7, 4], 9, [7, 7, 6, 4], 5, [7, 7, 6, 4, 5]),
        (7, [7, 5, 6, 4], 7, [6, 5, 4], 0, None),
        (6, [5, 4], 5, [4], 1, [4, 1]),
        (4, [1], 1, [], 3, [3]),
    ]


# ---------- the watch out bug ----------
def test_no_check_crashes_on_an_empty_heap():
    with pytest.raises(IndexError):
        last_stone_weight_no_check([8, 5, 3])
    with pytest.raises(IndexError):
        last_stone_weight_no_check([7, 7])
    assert last_stone_weight_no_check(STONES) == 3
    assert last_stone_weight([8, 5, 3]) == last_stone_weight([7, 7]) == 0


# ---------- the numbers on the cost card ----------
def test_cost_numbers():
    small, big = sample_pile(30), sample_pile(1000)
    assert comparisons_heap(small) < comparisons_sort(small) < 1000
    assert comparisons_sort(big) > 20 * comparisons_heap(big)

import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (block_string, crossing_letters, gap_looks, is_valid,  # noqa: E402
                      partition_each_gap, partition_every_cut, partition_labels,
                      partition_no_max, pieces_of, sweep_trace)

RUNGS = [partition_labels, partition_each_gap]
EXAMPLE = "kmkxsmxtvtz"


@pytest.mark.parametrize("s, want", [
    ("ababcbacadefegdehijhklij", [9, 7, 8]),  # official example 1
    ("eccbbbbdec", [10]),                     # official example 2
])
def test_official(s, want):
    for f in RUNGS:
        assert f(s) == want


@pytest.mark.parametrize("s, want", [
    (EXAMPLE, [7, 3, 1]),
    ("q", [1]),                  # one letter
    ("qqqqq", [5]),              # one letter repeated
    ("kmx", [1, 1, 1]),          # all different
    ("kmxk", [4]),               # first letter comes back at the end
    ("kkmm", [2, 2]),            # cut lands exactly between two blocks
])
def test_cases(s, want):
    for f in RUNGS + [partition_every_cut]:
        assert f(s) == want


def test_problem_cards():
    assert pieces_of(EXAMPLE, [7, 3, 1]) == ["kmkxsmx", "tvt", "z"]
    assert is_valid(["kmkxsmx", "tvt", "z"])
    # legal but too few pieces
    assert is_valid(["kmkxsmxtvt", "z"]) and is_valid([EXAMPLE])
    # a cut after "kmk" splits the m
    assert not is_valid(["kmk", "xsmxtvtz"])
    assert crossing_letters(EXAMPLE, 3) == ["m"]


def test_gap_walk_trace():
    assert [crossing_letters(EXAMPLE, g) for g in range(1, len(EXAMPLE))] == [
        ["k"], ["k", "m"], ["m"], ["m", "x"], ["m", "x"], ["x"], [], ["t"], ["t"], []]


def test_sweep_trace():
    assert sweep_trace(EXAMPLE) == [
        (0, "k", 2, 2, None), (1, "m", 5, 5, None), (2, "k", 2, 5, None),
        (3, "x", 6, 6, None), (4, "s", 4, 6, None), (5, "m", 5, 6, None),
        (6, "x", 6, 6, 7), (7, "t", 9, 9, None), (8, "v", 8, 9, None),
        (9, "t", 9, 9, 3), (10, "z", 10, 10, 1)]


def test_watch_out_bug():
    bad = partition_no_max(EXAMPLE)
    assert bad[0] == 3  # cuts right after "kmk"
    assert not is_valid(pieces_of(EXAMPLE, bad))


def test_cost_numbers():
    big = block_string()
    assert len(big) == 500 and len(set(big)) == 26
    assert len(partition_labels(big)) == 26
    assert gap_looks(big) == 19_704_554
    assert gap_looks(big) <= (500**3 - 500) // 6
    assert 2 ** (len(EXAMPLE) - 1) == 1024
    assert len(str(2 ** 499)) == 151


def test_random_against_every_cut():
    rng = random.Random(763)
    for _ in range(3000):
        n = rng.randint(1, 11)
        letters = "kmxstvz"[: rng.randint(1, 7)]
        s = "".join(rng.choice(letters) for _ in range(n))
        want = partition_every_cut(s)
        for f in RUNGS:
            assert f(s) == want, s
        assert is_valid(pieces_of(s, want))


def test_random_long_strings():
    rng = random.Random(55)
    for _ in range(500):
        s = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz"[: rng.randint(1, 26)])
                    for _ in range(rng.randint(1, 500)))
        sizes = partition_labels(s)
        assert sizes == partition_each_gap(s)
        assert sum(sizes) == len(s) and len(sizes) <= 26
        assert is_valid(pieces_of(s, sizes))

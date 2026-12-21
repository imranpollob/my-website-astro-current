import os, random, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (bug_by_start, bug_strict, clear_groups, dp_trace, erase_brute, erase_dp,
                      erase_overlap_intervals, greedy_trace, is_clear, overlaps)

RUNGS = [erase_brute, erase_dp, erase_overlap_intervals]

# the example the short draws, in input order
EX = [(6, 12), (10, 16), (1, 7), (0, 13), (11, 14), (7, 9)]


def test_official_examples():
    for f in RUNGS:
        assert f([[1, 2], [2, 3], [3, 4], [1, 3]]) == 1
        assert f([[1, 2], [1, 2], [1, 2]]) == 2
        assert f([[1, 2], [2, 3]]) == 0


def test_touching_is_not_overlap():
    assert not overlaps((1, 2), (2, 3))
    assert overlaps((1, 3), (2, 4))
    assert overlaps((0, 9), (2, 3))      # nested
    assert is_clear([(2, 5), (5, 8), (8, 11)])


def test_edge_cases():
    for f in RUNGS:
        assert f([[5, 6]]) == 0
        assert f([[-5, 5], [-3, -1], [0, 2]]) == 1      # negatives, one long one
        assert f([[0, 9], [1, 2], [3, 4], [5, 6]]) == 1   # long interval around three small ones
        assert f([[2, 5], [5, 8], [8, 11]]) == 0
        assert f([[1, 4], [2, 3]]) == 1                   # nested
        assert f([[-50000, 50000], [-50000, 0], [0, 50000]]) == 1


def test_example_numbers():
    for f in RUNGS:
        assert f(EX) == 3
        assert f(sorted(EX)) == 3
    ivs, best, follows = dp_trace(EX)
    assert ivs == [(0, 13), (1, 7), (6, 12), (7, 9), (10, 16), (11, 14)]
    assert best == [1, 1, 1, 2, 3, 3]
    assert follows == [[], [], [], [1], [1, 3], [1, 3]]
    assert 6 * 5 // 2 == 15


def test_greedy_trace():
    rows = greedy_trace(EX)
    assert rows == [((1, 7), "keep", 7, 0), ((7, 9), "keep", 9, 0), ((6, 12), "skip", 9, 1),
                    ((0, 13), "skip", 9, 2), ((11, 14), "keep", 14, 2), ((10, 16), "skip", 14, 3)]


def test_wrong_versions_really_are_wrong():
    assert bug_by_start(EX) == 5            # keeps only (0, 13)
    assert bug_strict([[2, 5], [5, 8]]) == 1 and erase_overlap_intervals([[2, 5], [5, 8]]) == 0
    assert bug_strict([[1, 2], [2, 3]]) == 1


def test_brute_force_numbers_for_the_cards():
    total, clear, top = clear_groups(EX)
    assert (total, clear, top) == (64, 14, 3)
    # a clashing pair is rechecked in every group that holds both
    assert 2 ** (len(EX) - 2) == 16


def test_random_rungs_agree():
    rnd = random.Random(435)
    for _ in range(1500):
        n = rnd.randint(1, 9)
        ivs = []
        for _ in range(n):
            s = rnd.randint(-6, 8)
            ivs.append([s, s + rnd.randint(1, 7)])
        want = erase_brute(ivs)
        assert erase_dp(ivs) == want, ivs
        assert erase_overlap_intervals(ivs) == want, ivs


def test_random_greedy_vs_dp_larger():
    rnd = random.Random(7)
    for _ in range(300):
        n = rnd.randint(1, 60)
        ivs = []
        for _ in range(n):
            s = rnd.randint(-100, 100)
            ivs.append([s, s + rnd.randint(1, 40)])
        assert erase_overlap_intervals(ivs) == erase_dp(ivs), ivs


def test_greedy_is_fast_at_the_limit():
    rnd = random.Random(1)
    ivs = []
    for _ in range(100_000):
        s = rnd.randint(-50_000, 49_999)
        ivs.append([s, rnd.randint(s + 1, 50_000)])
    t = time.time()
    r = erase_overlap_intervals(ivs)
    assert time.time() - t < 2 and 0 <= r < len(ivs)


def test_input_not_changed():
    ivs = [[3, 4], [1, 2]]
    erase_overlap_intervals(ivs)
    assert ivs == [[3, 4], [1, 2]]

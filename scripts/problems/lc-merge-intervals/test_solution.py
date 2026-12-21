import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import (bug_copy_end, bug_no_sort, bug_strict, merge, merge_brute, overlaps,  # noqa: E402
                      pair_checks_one_scan, trace, trace_brute)

EX = [(9, 11), (2, 5), (16, 18), (4, 8), (0, 3), (5, 7), (11, 13)]
RUNGS = [merge_brute, merge]


def norm(r):
    return sorted(tuple(x) for x in r)


OFFICIAL = [
    ([[1, 3], [2, 6], [8, 10], [15, 18]], [[1, 6], [8, 10], [15, 18]]),
    ([[1, 4], [4, 5]], [[1, 5]]),
    ([[4, 7], [1, 4]], [[1, 7]]),
]
OWN = [
    (EX, [(0, 8), (9, 13), (16, 18)]),
    ([[1, 3], [5, 7], [2, 6]], [[1, 7]]),      # joined only through a later one
    ([[5, 5]], [[5, 5]]),                       # single, zero length
    ([[3, 3], [3, 3]], [[3, 3]]),               # duplicates, zero length
    ([[2, 6], [6, 9]], [[2, 9]]),               # touching
    ([[1, 10], [3, 6]], [[1, 10]]),             # nested
    ([[1, 2], [4, 5]], [[1, 2], [4, 5]]),       # gap
    ([[0, 0], [1, 1]], [[0, 0], [1, 1]]),
    ([[0, 10000], [10000, 10000]], [[0, 10000]]),
]


def test_fixed_cases():
    for f in RUNGS:
        for inp, want in OFFICIAL + OWN:
            assert norm(f(inp)) == norm(want), (f.__name__, inp)


def test_does_not_change_input():
    for f in RUNGS:
        inp = [[4, 7], [1, 4], [9, 9]]
        keep = [r[:] for r in inp]
        f(inp)
        assert inp == keep


def test_merge_is_sorted_and_disjoint():
    for _ in range(300):
        ivs = rand_ivs(random.Random(_))
        out = merge(ivs)
        assert out == sorted(out)
        for a, b in zip(out, out[1:]):
            assert a[1] < b[0]


def rand_ivs(rng, n=None, hi=20):
    n = n or rng.randint(1, 12)
    out = []
    for _ in range(n):
        a = rng.randint(0, hi)
        b = rng.randint(a, min(hi, a + rng.choice([0, 1, 2, 4, 8])))
        out.append((a, b))
    return out


def point_cover(ivs, hi):
    """Independent check: the points covered by the union, on a grid of half-integers."""
    pts = set()
    for a, b in ivs:
        t = 2 * a
        while t <= 2 * b:
            pts.add(t)
            t += 1
    return pts


def test_random_against_brute_and_coverage():
    rng = random.Random(56)
    for k in range(2000):
        ivs = rand_ivs(rng, hi=rng.choice([6, 12, 20]))
        a, b = merge_brute(ivs), merge(ivs)
        assert norm(a) == norm(b), ivs
        # the merged blocks cover exactly the same points and are as few as possible
        assert point_cover(b, 20) == point_cover(ivs, 20)
        # a block that touches another would have been merged: sorted, strictly separated
        for x, y in zip(b, b[1:]):
            assert x[1] < y[0]


def test_example_trace_brute():
    steps = trace_brute(EX)
    assert [(s[0], s[1], s[2], s[3], s[4]) for s in steps] == [
        (0, 6, (9, 11), (11, 13), (9, 13)),
        (1, 3, (2, 5), (4, 8), (2, 8)),
        (1, 3, (2, 8), (0, 3), (0, 8)),
        (1, 3, (0, 8), (5, 7), (0, 8)),
    ]
    assert steps[0][5] == [(9, 13), (2, 5), (16, 18), (4, 8), (0, 3), (5, 7)]
    assert steps[-1][5] == [(9, 13), (0, 8), (16, 18)]


def test_example_trace_sweep():
    t = trace(EX)
    assert [(s[0], s[1], s[2]) for s in t] == [
        (0, 3, "new"), (2, 5, "stretch"), (4, 8, "stretch"), (5, 7, "keep"),
        (9, 11, "new"), (11, 13, "stretch"), (16, 18, "new")]
    assert t[-1][3] == [(0, 8), (9, 13), (16, 18)]
    assert t[3][3] == [(0, 8)]
    assert t[5][3] == [(0, 8), (9, 13)]


def test_one_pass_over_pairs_is_not_enough():
    # [1,3] and [5,7] only join through [2,6]; checking pairs in one pass in this order misses it
    ivs = [[1, 3], [5, 7], [2, 6]]
    one_pass = [r[:] for r in ivs]
    for i in range(len(one_pass)):
        for j in range(i + 1, len(one_pass)):
            if one_pass[i] is not None and one_pass[j] is not None and overlaps(one_pass[i], one_pass[j]):
                one_pass[i] = [min(one_pass[i][0], one_pass[j][0]), max(one_pass[i][1], one_pass[j][1])]
                one_pass[j] = None
    left = [r for r in one_pass if r is not None]
    assert len(left) == 2  # still two blocks: the pass was not enough
    assert norm(merge_brute(ivs)) == [(1, 7)]


def test_bugs_really_are_wrong():
    assert bug_no_sort([[4, 7], [1, 4]]) == [[4, 7]]  # the range from 1 to 4 is lost
    assert merge([[4, 7], [1, 4]]) == [[1, 7]]
    assert bug_strict([[2, 6], [6, 9]]) == [[2, 6], [6, 9]]
    assert merge([[2, 6], [6, 9]]) == [[2, 9]]
    assert bug_copy_end([[1, 10], [3, 6]]) == [[1, 6]]
    assert merge([[1, 10], [3, 6]]) == [[1, 10]]
    # and each bug is caught by the random cases
    rng = random.Random(1)
    seen = {bug_no_sort: 0, bug_strict: 0, bug_copy_end: 0}
    for _ in range(500):
        ivs = rand_ivs(rng)
        for f in seen:
            if norm(f(ivs)) != norm(merge(ivs)):
                seen[f] += 1
    assert all(v > 0 for v in seen.values()), seen


def test_cost_numbers():
    assert pair_checks_one_scan(10000) == 49_995_000
    assert pair_checks_one_scan(7) == 21
    assert round(10000 * math.log2(10000)) == 132877


def test_checks_log_matches_brute():
    from solution import checks_log
    scans = checks_log(EX)
    assert [len(s) for s in scans] == [6, 7, 6, 5, 3]
    assert sum(len(s) for s in scans) == 27
    assert [s[-1][2] for s in scans] == [True, True, True, True, False]
    seen, repeats = set(), 0
    for s in scans:
        for a, b, hit in s:
            if (a, b) in seen:
                repeats += 1
            seen.add((a, b))
    assert (len(seen), repeats) == (19, 8)
    # random: the log's merges rebuild the brute answer
    rng = random.Random(7)
    for _ in range(300):
        ivs = rand_ivs(rng)
        assert sum(1 for s in checks_log(ivs) for c in s if c[2]) == len(ivs) - len(merge(ivs))

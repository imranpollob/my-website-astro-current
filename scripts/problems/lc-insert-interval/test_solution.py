import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import bug_touch, insert, insert_sort_merge, sweep_trace, trace  # noqa: E402

RUNGS = [insert_sort_merge, insert]

# The short's example (our own numbers)
BLOCKS = [[0, 2], [3, 4], [6, 8], [9, 12], [13, 14], [16, 17]]
NEW = [5, 9]
ANSWER = [[0, 2], [3, 4], [5, 12], [13, 14], [16, 17]]


def oracle(intervals, new):
    """Independent check: double every coordinate, cover each range with integer points, read off the runs.
    Two ranges share a real point exactly when their doubled point sets touch or overlap."""
    pts = set()
    for s, e in intervals + [new]:
        pts.update(range(2 * s, 2 * e + 1))
    out, run = [], None
    for p in sorted(pts):
        if run and p == run[1] + 1:
            run[1] = p
        else:
            run = [p, p]
            out.append(run)
    return [[a // 2, b // 2] for a, b in out]


def check_all(intervals, new, want):
    for f in RUNGS + [oracle]:
        before = [list(x) for x in intervals]
        assert f(intervals, list(new)) == want, (f.__name__, intervals, new)
        assert intervals == before, f.__name__  # the input is not changed


def test_official_examples():
    check_all([[1, 3], [6, 9]], [2, 5], [[1, 5], [6, 9]])
    check_all([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8], [[1, 2], [3, 10], [12, 16]])


def test_our_example():
    check_all(BLOCKS, NEW, ANSWER)


def test_edge_cases():
    check_all([], [5, 7], [[5, 7]])                                    # empty list
    check_all([[2, 3]], [5, 7], [[2, 3], [5, 7]])                      # lands after everything
    check_all([[8, 9]], [5, 7], [[5, 7], [8, 9]])                      # lands before everything
    check_all([[1, 2], [8, 9]], [4, 5], [[1, 2], [4, 5], [8, 9]])      # lands in a gap
    check_all([[2, 4], [6, 10]], [4, 6], [[2, 10]])                    # touches on both sides
    check_all([[1, 5]], [2, 3], [[1, 5]])                              # inside one block
    check_all([[3, 5]], [1, 9], [[1, 9]])                              # swallows one block
    check_all([[1, 2], [4, 5], [7, 8]], [0, 100], [[0, 100]])          # swallows all
    check_all([[3, 8]], [1, 4], [[1, 8]])                              # sticks out on the left
    check_all([[3, 8]], [6, 11], [[3, 11]])                            # sticks out on the right
    check_all([[3, 5]], [5, 5], [[3, 5]])                              # a single point on the end
    check_all([[3, 5]], [2, 2], [[2, 2], [3, 5]])                      # a single point before
    check_all([[3, 3]], [3, 3], [[3, 3]])                              # identical points
    check_all([[1, 2], [3, 4]], [2, 3], [[1, 4]])                      # new bridges two blocks by touching both
    check_all([[1, 2], [3, 4]], [5, 5], [[1, 2], [3, 4], [5, 5]])      # after, no touch


def test_walk_trace():
    steps = trace(BLOCKS, NEW)
    assert steps == [
        ((0, 2), "before", 5, 9),
        ((3, 4), "before", 5, 9),
        ((6, 8), "touch", 5, 9),     # the end stays at 9: max(9, 8)
        ((9, 12), "touch", 5, 12),   # touching at 9 counts
        ((13, 14), "after", 5, 12),
        ((16, 17), "after", 5, 12),
    ]


def test_careful_cases():
    # the two mini cases on the "careful case" card
    assert insert([[3, 8]], [1, 5]) == [[1, 8]]
    assert insert([[2, 9]], [3, 7]) == [[2, 9]]
    assert insert([[3, 5]], [1, 9]) == [[1, 9]]
    # the three ways to land on the problem card
    assert insert([[0, 2], [3, 4], [9, 10]], [6, 8]) == [[0, 2], [3, 4], [6, 8], [9, 10]]
    assert insert([[0, 2], [3, 7], [9, 10]], [5, 8]) == [[0, 2], [3, 8], [9, 10]]
    assert insert([[0, 2], [3, 4], [5, 6], [9, 10]], [3, 7]) == [[0, 2], [3, 7], [9, 10]]


def test_bug_touch_is_wrong():
    # the watch-out card: with <= and >= a block that only touches is not merged
    blocks, new = [[0, 5], [8, 11]], [5, 8]
    assert insert(blocks, new) == [[0, 11]]
    assert bug_touch(blocks, new) == [[0, 5], [5, 8], [8, 11]]
    assert bug_touch(BLOCKS, NEW) != ANSWER


def test_cost_numbers():
    import math
    assert round(10000 * math.log2(10000)) == 132877  # "about a hundred and thirty three thousand"


def make_blocks(rng, n, hi):
    """Sorted, non-overlapping blocks (no shared points) inside [0, hi]."""
    cuts = sorted(rng.sample(range(hi + 1), min(hi + 1, 2 * n)))
    blocks = []
    for i in range(0, len(cuts) - 1, 2):
        blocks.append([cuts[i], cuts[i + 1]])
    # sometimes make a block a single point
    for b in blocks:
        if rng.random() < 0.1:
            b[1] = b[0]
    return blocks


def test_random_against_oracle():
    rng = random.Random(57)
    for _ in range(3000):
        hi = rng.choice([6, 12, 25, 60])
        blocks = make_blocks(rng, rng.randint(0, 8), hi)
        a = rng.randint(0, hi)
        b = rng.randint(a, hi) if rng.random() < 0.8 else a
        new = [a, b]
        want = oracle(blocks, new)
        for f in RUNGS:
            assert f([list(x) for x in blocks], list(new)) == want, (f.__name__, blocks, new)
        # the trace agrees with the answer
        steps = trace([tuple(x) for x in blocks], tuple(new))
        if steps:
            s, e = steps[-1][2], steps[-1][3]
            assert [s, e] in want


def test_random_larger():
    rng = random.Random(570)
    for _ in range(300):
        blocks = make_blocks(rng, rng.randint(0, 40), 300)
        a = rng.randint(0, 300)
        new = [a, rng.randint(a, 300)]
        want = oracle(blocks, new)
        assert insert(blocks, new) == want
        assert insert_sort_merge(blocks, new) == want


def test_sweep_trace():
    ivs, snaps = sweep_trace(BLOCKS, NEW)
    assert ivs == [[0, 2], [3, 4], [5, 9], [6, 8], [9, 12], [13, 14], [16, 17]]
    assert snaps == [
        [[0, 2]],
        [[0, 2], [3, 4]],
        [[0, 2], [3, 4], [5, 9]],
        [[0, 2], [3, 4], [5, 9]],                    # 6-8 is inside: the end stays 9
        [[0, 2], [3, 4], [5, 12]],                   # 9 is at or before 9: stretch to 12
        [[0, 2], [3, 4], [5, 12], [13, 14]],
        [[0, 2], [3, 4], [5, 12], [13, 14], [16, 17]],
    ]
    assert snaps[-1] == ANSWER


def test_python_sort_is_near_linear_here():
    """The cost cards say Python's own sort finishes in about n steps on a sorted list plus one range."""
    import functools
    count = [0]

    def cmp(a, b):
        count[0] += 1
        return (a > b) - (a < b)

    n = 10000
    blocks = [[3 * i, 3 * i + 1] for i in range(n)]
    sorted(blocks + [[3 * n // 2 + 1, 3 * n // 2 + 1]], key=functools.cmp_to_key(cmp))
    assert n <= count[0] <= 1.05 * n

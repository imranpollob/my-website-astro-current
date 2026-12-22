import math
import random

from solution import k_closest, k_closest_sort, k_closest_wrong_top, squared, trace_heap

# the seven points every figure uses
OURS = [(4, 3), (-2, -3), (1, 4), (0, -2), (5, 2), (-3, 0), (-4, 2)]
ANSWER = [(-3, 0), (-2, -3), (0, -2)]


def norm(points):
    return sorted(tuple(p) for p in points)


def is_answer(points, k, out):
    """Independent check: k points of the input, none farther than any point left out."""
    rest = [tuple(p) for p in points]
    for p in out:
        rest.remove(tuple(p))
    return len(out) == k and (not rest or max(map(squared, out)) <= min(map(squared, rest)))


def unique(points, k):
    d = sorted(map(squared, points))
    return k == len(d) or d[k - 1] < d[k]


def check(points, k):
    for f in (k_closest_sort, k_closest):
        out = f(points, k)
        assert is_answer(points, k, out), (f.__name__, points, k, out)
    if unique(points, k):
        assert norm(k_closest(points, k)) == norm(k_closest_sort(points, k))


def test_official_examples():
    for points, k, want in [([[1, 3], [-2, 2]], 1, [[-2, 2]]),
                            ([[3, 3], [5, -1], [-2, 4]], 2, [[3, 3], [-2, 4]])]:
        for f in (k_closest_sort, k_closest):
            assert norm(f(points, k)) == norm(want)


def test_our_example():
    assert norm(k_closest(OURS, 3)) == ANSWER
    assert norm(k_closest_sort(OURS, 3)) == ANSWER
    assert [squared(p) for p in OURS] == [25, 13, 17, 4, 29, 9, 20]
    assert [squared(p) for p in k_closest_sort(OURS, 7)] == [4, 9, 13, 17, 20, 25, 29]
    assert len({squared(p) for p in OURS}) == len(OURS)


def test_edges():
    check([[0, 0]], 1)
    check([[0, 0], [1, 1], [-1, -2]], 1)
    assert norm(k_closest(OURS, len(OURS))) == norm(OURS)           # k equals n
    check([[10000, 10000], [-10000, -10000], [10000, -9999]], 1)    # largest coordinates
    assert squared((10000, 10000)) == 200_000_000
    check([[2, 2], [2, 2], [5, 5]], 2)                              # repeated point, both kept
    check([[-1, -1], [1, 1], [3, 0]], 2)                            # tie inside the answer


def test_random():
    rng = random.Random(973)
    ran = 0
    while ran < 4000:
        n = rng.randint(1, 30)
        span = rng.choice([3, 8, 50, 10000])
        points = [[rng.randint(-span, span), rng.randint(-span, span)] for _ in range(n)]
        k = rng.randint(1, n)
        if not unique(points, k):
            continue
        check(points, k)
        ran += 1


def test_random_with_ties():
    rng = random.Random(7)
    for _ in range(1500):
        n = rng.randint(1, 15)
        points = [[rng.randint(-2, 2), rng.randint(-2, 2)] for _ in range(n)]
        check(points, rng.randint(1, n))


def test_random_large():
    rng = random.Random(11)
    for _ in range(10):
        points = [[rng.randint(-10000, 10000), rng.randint(-10000, 10000)] for _ in range(10_000)]
        k = rng.randint(1, 10_000)
        if unique(points, k):
            check(points, k)


def test_trace_walk():
    ev = trace_heap(OURS, 3)
    assert [(e[1], e[2]) for e in ev] == [(25, "push"), (13, "push"), (17, "push"), (4, "replace"),
                                          (29, "skip"), (9, "replace"), (20, "skip")]
    tops = [[squared(p) for p in e[4]] for e in ev]
    assert tops == [[25], [25, 13], [25, 13, 17], [17, 13, 4], [17, 13, 4], [13, 9, 4], [13, 9, 4]]
    assert [squared(e[3]) for e in ev if e[3]] == [25, 17]


def test_trace_wrong_top():
    ev = trace_heap(OURS, 3, sign=1)
    assert [(e[1], e[2]) for e in ev] == [(25, "push"), (13, "push"), (17, "push"), (4, "replace"),
                                          (29, "skip"), (9, "skip"), (20, "skip")]
    assert [squared(p) for p in ev[2][4]] == [13, 25, 17]
    assert [squared(p) for p in ev[-1][4]] == [4, 25, 17]
    assert norm(k_closest_wrong_top(OURS, 3)) != ANSWER
    assert sorted(map(squared, k_closest_wrong_top(OURS, 3))) == [4, 17, 25]


def test_cost_numbers():
    """The figures quote these: n = 10,000 points, k = 10."""
    n, k = 10_000, 10
    assert round(n * math.log2(n), -3) == 133_000
    assert round(n * math.log2(k), -3) == 33_000

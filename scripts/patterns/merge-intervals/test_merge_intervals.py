import random
from merge_intervals import merge, insert

EXAMPLE = [[7, 10], [1, 4], [12, 14], [3, 6], [8, 9]]


def overlap(a, b):
    # closed intervals: touching ends count as overlap
    return a[0] <= b[1] and b[0] <= a[1]


def brute_merge(intervals):
    """Merge any overlapping pair, repeat until nothing changes. Shares no logic with the sweep."""
    ivs = [list(iv) for iv in intervals]
    changed = True
    while changed:
        changed = False
        for i in range(len(ivs)):
            for j in range(i + 1, len(ivs)):
                if overlap(ivs[i], ivs[j]):
                    a, b = ivs[i], ivs.pop(j)
                    ivs[i] = [min(a[0], b[0]), max(a[1], b[1])]
                    changed = True
                    break
            if changed:
                break
    return sorted(ivs)


def rand_ivs(rng, k, hi=20):
    out = []
    for _ in range(k):
        s = rng.randint(0, hi)
        out.append([s, s + rng.randint(0, 6)])
    return out


def test_example():
    assert merge(EXAMPLE) == [[1, 6], [7, 10], [12, 14]]


def test_edges():
    assert merge([]) == []
    assert merge([[2, 5]]) == [[2, 5]]
    assert merge([[1, 3], [3, 5]]) == [[1, 5]]          # touching merges
    assert merge([[1, 2], [3, 4]]) == [[1, 2], [3, 4]]  # a gap stays
    assert merge([[1, 10], [2, 3]]) == [[1, 10]]        # contained: keep the larger end
    assert merge([[4, 6], [4, 6]]) == [[4, 6]]          # duplicates
    assert merge([[5, 7], [1, 3], [3, 6]]) == [[1, 7]]


def test_input_not_changed():
    ivs = [[1, 4], [3, 6]]
    merge(ivs)
    assert ivs == [[1, 4], [3, 6]]


def test_random_merge_against_brute():
    rng = random.Random(5)
    for _ in range(3000):
        ivs = rand_ivs(rng, rng.randint(0, 9))
        assert merge(ivs) == brute_merge(ivs)


def test_insert_example():
    assert insert([[1, 2], [4, 6], [8, 9], [11, 13]], [5, 10]) == [[1, 2], [4, 10], [11, 13]]


def test_insert_edges():
    assert insert([], [3, 4]) == [[3, 4]]
    assert insert([[5, 6]], [1, 2]) == [[1, 2], [5, 6]]
    assert insert([[1, 2]], [5, 6]) == [[1, 2], [5, 6]]
    assert insert([[1, 2], [5, 6]], [2, 5]) == [[1, 6]]
    assert insert([[1, 9]], [3, 4]) == [[1, 9]]


def test_random_insert_against_brute():
    rng = random.Random(6)
    for _ in range(3000):
        ivs = merge(rand_ivs(rng, rng.randint(0, 8)))   # sorted, no overlaps
        new = rand_ivs(rng, 1)[0]
        assert insert(ivs, new) == brute_merge(ivs + [new])


def sweep_trace(intervals):
    """The steps the walk card shows: (interval, action, blocks after)."""
    out, steps = [], []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
            steps.append(((s, e), "extend", [tuple(b) for b in out]))
        else:
            out.append([s, e])
            steps.append(((s, e), "new", [tuple(b) for b in out]))
    return steps


def test_walk_trace():
    assert sweep_trace(EXAMPLE) == [
        ((1, 4), "new", [(1, 4)]),
        ((3, 6), "extend", [(1, 6)]),
        ((7, 10), "new", [(1, 6), (7, 10)]),
        ((8, 9), "extend", [(1, 6), (7, 10)]),   # contained: the end stays 10
        ((12, 14), "new", [(1, 6), (7, 10), (12, 14)]),
    ]


def test_insert_trace():
    ivs, new = [[1, 2], [4, 6], [8, 9], [11, 13]], [5, 10]
    start, end = new
    copied = [iv for iv in ivs if iv[1] < start]
    absorbed = [iv for iv in ivs if not (iv[1] < start or iv[0] > end)]
    after = [iv for iv in ivs if iv[0] > end]
    assert (copied, absorbed, after) == ([[1, 2]], [[4, 6], [8, 9]], [[11, 13]])
    assert [min([start] + [a[0] for a in absorbed]), max([end] + [a[1] for a in absorbed])] == [4, 10]


def test_pair_counts():
    n = 100_000
    assert 5 * 4 // 2 == 10
    assert n * (n - 1) // 2 == 4_999_950_000


def test_intersect():
    from merge_intervals import intersect
    assert intersect([[1, 3], [5, 9]], [[2, 6], [8, 10]]) == [[2, 3], [5, 6], [8, 9]]
    assert intersect([], [[1, 2]]) == []
    rng = random.Random(7)
    for _ in range(3000):
        a, b = merge(rand_ivs(rng, rng.randint(0, 6))), merge(rand_ivs(rng, rng.randint(0, 6)))
        pieces = [[max(x[0], y[0]), min(x[1], y[1])] for x in a for y in b if overlap(x, y)]
        assert intersect(a, b) == sorted(pieces)

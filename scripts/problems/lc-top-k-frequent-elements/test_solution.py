import random

import pytest

from solution import (top_k_sort, top_k_heap, top_k_buckets, top_k_buckets_too_small,
                      trace_count, trace_sort, trace_heap, trace_buckets)

RUNGS = [top_k_sort, top_k_heap, top_k_buckets]
OURS = ([6, 1, 6, 9, 4, 6, 4, 4, 2, 4], 2)


def reference(nums, k):
    """Straight from the statement: count each value by scanning, rank by count, take k."""
    distinct = []
    for x in nums:
        if x not in distinct:
            distinct.append(x)
    counts = [(sum(1 for y in nums if y == x), x) for x in distinct]
    counts.sort(reverse=True)
    return {x for _, x in counts[:k]}


def unique_answer(nums, k):
    """The statement promises the k most frequent are unambiguous: no tie across the cut."""
    cs = sorted((nums.count(x) for x in set(nums)), reverse=True)
    return k == len(cs) or cs[k - 1] > cs[k]


def check(nums, k):
    assert 1 <= k <= len(set(nums)) and unique_answer(nums, k)
    want = reference(nums, k)
    for f in RUNGS:
        got = f(list(nums), k)
        assert len(got) == k and set(got) == want, (f.__name__, nums, k, got)
    return want


def test_official_examples():
    assert check([1, 1, 1, 2, 2, 3], 2) == {1, 2}
    assert check([1], 1) == {1}
    assert check([1, 2, 1, 2, 1, 2, 3, 1, 3, 2], 2) == {1, 2}


def test_our_example():
    assert check(*OURS) == {4, 6}
    assert set(top_k_buckets(*OURS)) == {4, 6}


def test_edge_cases():
    assert check([5], 1) == {5}                                  # one element
    assert check([7, 7, 7, 7], 1) == {7}                         # one value fills the list
    assert check([3, 1, 2], 3) == {1, 2, 3}                      # k is every distinct value
    assert check([-4, -4, 9, 9, 9, 0, 0, -4, -4], 2) == {-4, 9}  # negatives
    assert check([10000, -10000, 10000], 1) == {10000}           # largest values
    assert check([1, 2, 2, 3, 3, 3], 2) == {2, 3}                # all counts differ
    assert check([4, 4, 4, 1, 2, 3], 1) == {4}                   # the rest tie, but not at the cut
    assert check([1, 1, 2, 2, 3, 4], 2) == {1, 2}                # a tie below the cut


def test_buckets_returns_biggest_first():
    assert top_k_buckets(*OURS) == [4, 6]
    assert top_k_sort(*OURS) == [4, 6]


def test_the_bug_needs_bucket_n():
    # one repeated value: its count is n, and there is no bucket n when only n buckets exist
    with pytest.raises(IndexError):
        top_k_buckets_too_small([7], 1)
    with pytest.raises(IndexError):
        top_k_buckets_too_small([7, 7, 7], 1)
    assert top_k_buckets([7], 1) == [7]
    assert top_k_buckets([7, 7, 7], 1) == [7]


def test_random_all_rungs_against_reference():
    rng = random.Random(347)
    ran = 0
    while ran < 1500:
        n = rng.randint(1, 40)
        span = rng.choice([2, 4, 8, 20, 10001])
        nums = [rng.randint(-span, span) for _ in range(n)]
        d = len(set(nums))
        k = rng.randint(1, d)
        if not unique_answer(nums, k):
            continue
        check(nums, k)
        ran += 1
    assert ran == 1500


def test_random_large():
    rng = random.Random(11)
    ran = 0
    while ran < 40:
        n = rng.randint(500, 2000)
        nums = [int(rng.gauss(0, 30)) for _ in range(n)]
        k = rng.randint(1, min(20, len(set(nums))))
        if not unique_answer(nums, k):
            continue
        check(nums, k)
        ran += 1


# ---------- the traces the walks show ----------
def test_trace_count():
    ev = trace_count(OURS[0])
    assert len(ev) == 10
    assert ev[0][:3] == (0, 6, 1) and ev[-1][3] == {6: 3, 1: 1, 9: 1, 4: 4, 2: 1}
    assert [e[2] for e in ev] == [1, 1, 2, 1, 1, 3, 2, 3, 1, 4]


def test_trace_sort():
    first, ranked, top = trace_sort(*OURS)
    assert first == [(6, 3), (1, 1), (9, 1), (4, 4), (2, 1)]
    assert ranked[:2] == [(4, 4), (6, 3)] and top == [(4, 4), (6, 3)]
    assert sorted(c for _, c in ranked) == [1, 1, 1, 3, 4]


def test_trace_heap():
    ev = trace_heap(*OURS)
    assert [(e[0], e[1], e[2]) for e in ev] == [(6, 3, "push"), (1, 1, "push"), (9, 1, "skip"), (4, 4, "replace"), (2, 1, "skip")]
    assert ev[1][4] == [(1, 1), (3, 6)]
    assert ev[3][3] == (1, 1) and ev[3][4] == [(3, 6), (4, 4)]
    assert ev[-1][4] == [(3, 6), (4, 4)]


def test_trace_buckets():
    fills, reads, out, buckets = trace_buckets(*OURS)
    assert fills == [(6, 3), (1, 1), (9, 1), (4, 4), (2, 1)]
    assert buckets[1] == [1, 9, 2] and buckets[3] == [6] and buckets[4] == [4]
    assert [i for i, b in enumerate(buckets) if b] == [1, 3, 4]
    assert len(buckets) == 11
    assert [r[0] for r in reads] == [10, 9, 8, 7, 6, 5, 4, 3]
    assert reads[6][1:] == ([4], [4]) and reads[7][1:] == ([6], [4, 6])
    assert out == [4, 6]


def test_limit_numbers():
    """The figures quote these: n = 100,000, at most 20,001 distinct values, k up to the number of distinct values."""
    import math
    n, u = 100_000, 20_001
    sort_steps = n + u * math.log2(u)
    heap_k10 = n + u * math.log2(10)
    heap_kbig = n + u * math.log2(10_000)
    bucket = n + u + (n + 1)
    assert round(sort_steps, -4) == 390_000
    assert round(heap_k10, -4) == 170_000
    assert round(heap_kbig, -4) == 370_000
    assert round(bucket, -4) == 220_000

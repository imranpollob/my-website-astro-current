import random

from solution import (count_trace, heap_trace, min_rooms, min_rooms_buggy_less_than, min_rooms_count,
                      min_rooms_scan, min_rooms_sweep, scan_trace, sweep_trace)

RUNGS = [min_rooms_count, min_rooms_scan, min_rooms, min_rooms_sweep]

# our walk example (hours), given out of order
M = [[12, 16], [8, 11], [9, 15], [11, 13], [10, 12]]
# a second example: a chain of touching meetings, and a meeting nested inside another
M2 = [[9, 10], [10, 11], [11, 12]]


def oracle(intervals):
    # straight from the statement: a meeting [s, e] fills the hour slots s .. e-1.
    # Rooms needed = the most meetings that fill one slot. Independent of every rung.
    best = 0
    for t in range(max((e for _, e in intervals), default=0)):
        best = max(best, sum(1 for s, e in intervals if s <= t < e))
    return best


def check(intervals, want):
    assert oracle(intervals) == want, (intervals, oracle(intervals))
    for f in RUNGS:
        assert f([list(m) for m in intervals]) == want, (f.__name__, intervals)


def test_official_examples():
    # LeetCode 253 and NeetCode's free version (0 <= length, touching is not a conflict)
    check([[0, 30], [5, 10], [15, 20]], 2)
    check([[7, 10], [2, 4]], 1)
    check([[0, 40], [5, 10], [15, 20]], 2)
    check([[4, 9]], 1)
    check([[0, 8], [8, 10]], 1)          # NeetCode's note: touching is not a conflict


def test_our_examples():
    check(M, 3)
    check(M2, 1)
    check([[8, 11], [9, 15], [10, 12], [11, 13], [12, 16]], 3)


def test_edge_cases():
    assert min_rooms([]) == 0 and min_rooms_scan([]) == 0 and min_rooms_count([]) == 0
    assert min_rooms_sweep([]) == 0
    check([[3, 4]], 1)
    check([[9, 11]] * 4, 4)                       # all identical
    check([[1, 10], [2, 9], [3, 8], [4, 7]], 4)   # nested
    check([[1, 2], [2, 3], [3, 4], [4, 5]], 1)    # chain of touching
    check([[1, 2], [3, 4], [5, 6]], 1)            # gaps
    check([[1, 5], [1, 5], [5, 9], [5, 9]], 2)    # pairs touching
    check([[1, 3], [2, 4], [3, 5], [4, 6]], 2)
    check([[0, 1000000], [0, 1000000], [999999, 1000000]], 3)


def test_touching_bug():
    # the watch-out card: with < instead of <=, a touch is called a clash
    assert min_rooms_buggy_less_than([[9, 10], [10, 11]]) == 2
    assert min_rooms([[9, 10], [10, 11]]) == 1
    # a chain of three touching meetings gives 2 with the bug (not 3), 1 when right
    assert min_rooms_buggy_less_than([[9, 10], [10, 11], [11, 12]]) == 2
    assert min_rooms([[9, 10], [10, 11], [11, 12]]) == 1


def test_scan_looks_when_all_overlap():
    # the scan-cost card: eight meetings that all overlap need 0 + 1 + ... + 7 = 28 looks
    meetings = [[k, 20 + k] for k in range(8)]
    looks = sum(step[3] for step in scan_trace(meetings))
    assert looks == 28
    assert min_rooms(meetings) == 8


def test_random():
    rng = random.Random(253)
    for _ in range(3000):
        n = rng.randint(0, 9)
        hi = rng.choice([4, 6, 10, 20])
        iv = []
        for _ in range(n):
            s = rng.randint(0, hi - 1)
            e = rng.randint(s + 1, hi)
            iv.append([s, e])
        check(iv, oracle(iv))


def test_count_trace():
    # the obvious-way walk: the count at each start, in sorted order of start
    assert count_trace(sorted(M)) == [(8, 1), (9, 2), (10, 3), (11, 3), (12, 3)]


def test_scan_trace():
    t = scan_trace(M)
    assert [(s, e) for s, e, *_ in t] == [(8, 11), (9, 15), (10, 12), (11, 13), (12, 16)]
    # meeting 8-11: no rooms yet, opens room 0
    assert t[0] == (8, 11, [], 0, 0, True, [11])
    # 9-15: room 0 ends at 11, still busy at 9, opens room 1
    assert t[1] == (9, 15, [11], 1, 1, True, [11, 15])
    # 10-12: both busy, opens room 2
    assert t[2] == (10, 12, [11, 15], 2, 2, True, [11, 15, 12])
    # 11-13: room 0 frees at 11 (touching), reused after 1 look
    assert t[3] == (11, 13, [11, 15, 12], 1, 0, False, [13, 15, 12])
    # 12-16: room 0 busy to 13, room 1 busy to 15, room 2 free at 12: 3 looks
    assert t[4] == (12, 16, [13, 15, 12], 3, 2, False, [13, 15, 16])


def test_heap_trace():
    t = heap_trace(M)
    assert t[0] == (8, 11, [], None, [11])
    assert t[1] == (9, 15, [11], None, [11, 15])
    assert t[2] == (10, 12, [11, 15], None, [11, 12, 15])
    assert t[3] == (11, 13, [11, 12, 15], 11, [12, 13, 15])
    assert t[4] == (12, 16, [12, 13, 15], 12, [13, 15, 16])


def test_sweep_trace():
    starts, ends, steps = sweep_trace(M)
    assert starts == [8, 9, 10, 11, 12]
    assert ends == [11, 12, 13, 15, 16]
    assert steps == [(8, 0, False, 1), (9, 0, False, 2), (10, 0, False, 3),
                     (11, 0, True, 3), (12, 1, True, 3)]

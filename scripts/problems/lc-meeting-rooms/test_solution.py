import random

from solution import can_attend_all, can_attend_all_pairs, pair_trace, walk_trace

RUNGS = [can_attend_all_pairs, can_attend_all]


def brute(intervals):
    # straight from the statement: a person is in one place at a time.
    # A meeting [s, e] fills the hour slots s, s+1, ..., e-1. Two meetings
    # clash exactly when they fill a common slot.
    seen = set()
    for s, e in intervals:
        slots = set(range(s, e))
        if seen & slots:
            return False
        seen |= slots
    return True


def check(intervals, want):
    assert brute(intervals) == want
    for f in RUNGS:
        assert f([list(m) for m in intervals]) == want, (f.__name__, intervals)


def test_official_examples():
    check([[0, 30], [5, 10], [15, 20]], False)
    check([[7, 10], [2, 4]], True)


def test_our_examples():
    check([[13, 15], [9, 11], [14, 16], [11, 12]], False)   # the clash walk
    check([[15, 17], [8, 10], [12, 13], [10, 12]], True)    # the true walk
    check([[8, 12], [9, 10], [11, 13]], False)              # why-it-works card


def test_edge_cases():
    check([], True)
    check([[3, 4]], True)
    check([[9, 11], [11, 12]], True)        # touching is fine
    check([[11, 12], [9, 11]], True)        # touching, given backwards
    check([[9, 11], [10, 12]], False)
    check([[9, 11], [9, 10]], False)        # same start
    check([[9, 11], [9, 11]], False)        # identical
    check([[1, 10], [3, 4]], False)         # one inside another
    check([[1, 10], [3, 4], [20, 21]], False)
    check([[1, 2], [2, 3], [3, 4], [4, 5]], True)


def test_touching_bug():
    # the bug: using <= calls touching meetings a clash
    def buggy(intervals):
        m = sorted(intervals)
        return all(m[i][0] > m[i - 1][1] for i in range(1, len(m)))

    assert buggy([[9, 11], [11, 12]]) is False
    assert can_attend_all([[9, 11], [11, 12]]) is True


def test_pair_trace():
    events, ok = pair_trace([[13, 15], [9, 11], [14, 16], [11, 12]])
    assert not ok
    assert events == [(0, 1, False), (0, 2, True)]
    events, ok = pair_trace([[15, 17], [8, 10], [12, 13], [10, 12]])
    assert ok and len(events) == 6 and not any(e[2] for e in events)


def test_walk_trace():
    meetings, events, ok = walk_trace([[13, 15], [9, 11], [14, 16], [11, 12]])
    assert not ok
    assert meetings == [[9, 11], [11, 12], [13, 15], [14, 16]]
    assert events == [(1, 11, 11, False), (2, 13, 12, False), (3, 14, 15, True)]
    meetings, events, ok = walk_trace([[15, 17], [8, 10], [12, 13], [10, 12]])
    assert ok
    assert meetings == [[8, 10], [10, 12], [12, 13], [15, 17]]
    assert events == [(1, 10, 10, False), (2, 12, 12, False), (3, 15, 13, False)]


def test_why_it_works_card():
    # sorted: i=8-12, i+1=9-10, j=11-13. i clashes with j, and i also clashes with i+1.
    m = [[8, 12], [9, 10], [11, 13]]
    assert m[2][0] < m[0][1] and m[1][0] <= m[2][0] and m[1][0] < m[0][1]


def rand_meetings(rng, n, horizon):
    out = []
    for _ in range(n):
        s = rng.randrange(0, horizon)
        out.append([s, rng.randrange(s + 1, horizon + 2)])
    return out


def packed(rng, n):
    # a list with no clash, made by cutting the day into pieces, then shuffled
    cuts = sorted(rng.sample(range(0, 60), n * 2))
    out = [[cuts[2 * i], cuts[2 * i + 1]] for i in range(n)]
    if rng.random() < 0.5 and n > 1:   # make some of them touch
        for i in range(n - 1):
            if rng.random() < 0.5:
                out[i + 1][0] = out[i][1]
    rng.shuffle(out)
    return out


def test_random_against_brute():
    rng = random.Random(7)
    trues = 0
    for k in range(5000):
        if k % 3 == 0:
            iv = packed(rng, rng.randint(0, 6))
            if rng.random() < 0.4 and iv:   # nudge one meeting, sometimes
                i = rng.randrange(len(iv))
                iv[i] = [max(0, iv[i][0] - rng.randint(0, 2)), iv[i][1] + rng.randint(0, 2)]
        else:
            iv = rand_meetings(rng, rng.randint(0, 7), rng.choice([8, 20, 50]))
        want = brute(iv)
        trues += want
        for f in RUNGS:
            assert f([list(m) for m in iv]) == want, (f.__name__, iv)
    assert 1000 < trues < 4000


def test_input_not_changed_and_large():
    iv = [[5, 6], [1, 2]]
    can_attend_all(iv)
    assert iv == [[5, 6], [1, 2]]
    big = [[2 * i, 2 * i + 1] for i in range(10_000)][::-1]
    assert can_attend_all(big) and can_attend_all_pairs(big[:300])
    big[5000] = [2 * 4999, 2 * 5001]
    assert can_attend_all(big) is False

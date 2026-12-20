import itertools
import random
from two_heaps import add, median, running_medians, max_capital, trace, capital_trace

STREAM = [5, 9, 2, 3, 7, 8]
PROFITS = [2, 4, 1, 6, 8]
CAPITAL = [1, 2, 3, 5, 9]


def brute_medians(stream):
    """Sort everything seen so far after each arrival. Shares no logic with the heaps."""
    out = []
    for i in range(1, len(stream) + 1):
        s = sorted(stream[:i])
        n = len(s)
        out.append(s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2)
    return out


def test_example():
    assert running_medians(STREAM) == [5, 7, 5, 4, 5, 6]


def test_example_trace():
    # exactly what the walk animation shows
    assert trace(STREAM) == [
        (5, "L", None, [5], [], 5),
        (9, "R", None, [5], [9], 7),
        (2, "L", None, [2, 5], [9], 5),
        (3, "L", ("L>R", 5), [2, 3], [5, 9], 4),
        (7, "R", None, [2, 3], [5, 7, 9], 5),
        (8, "R", ("R>L", 5), [2, 3, 5], [7, 8, 9], 6),
    ]


def test_edges():
    assert running_medians([]) == []
    assert running_medians([4]) == [4]
    assert running_medians([4, 4, 4]) == [4, 4, 4]          # duplicates
    assert running_medians([1, 2, 3, 4]) == [1, 1.5, 2, 2.5]
    assert running_medians([4, 3, 2, 1]) == [4, 3.5, 3, 2.5]
    assert running_medians([-3, 0, -1]) == [-3, -1.5, -1]   # negatives


def test_invariants_random():
    rng = random.Random(10)
    for _ in range(2000):
        small, large = [], []
        for num in [rng.randint(-20, 20) for _ in range(rng.randint(1, 15))]:
            add(small, large, num)
            assert abs(len(small) - len(large)) <= 1
            if small and large:
                assert -small[0] <= large[0]


def test_random_against_brute():
    rng = random.Random(11)
    for _ in range(3000):
        stream = [rng.randint(-30, 30) for _ in range(rng.randint(0, 25))]
        assert running_medians(stream) == brute_medians(stream)


def brute_capital(k, w, profits, capital):
    """Try every order of up to k distinct projects; each must be affordable when started."""
    best = w
    idx = range(len(profits))
    for r in range(1, min(k, len(profits)) + 1):
        for order in itertools.permutations(idx, r):
            cur, ok = w, True
            for i in order:
                if capital[i] > cur:
                    ok = False
                    break
                cur += profits[i]
            if ok:
                best = max(best, cur)
    return best


def test_capital_example():
    assert max_capital(3, 2, PROFITS, CAPITAL) == 20
    assert capital_trace(3, 2, PROFITS, CAPITAL) == [
        (2, [(1, 2), (2, 4)], 4, 6),
        (6, [(3, 1), (5, 6)], 6, 12),
        (12, [(9, 8)], 8, 20),
    ]


def test_capital_edges():
    assert max_capital(0, 5, [3], [0]) == 5
    assert max_capital(2, 0, [3, 4], [1, 1]) == 0          # nothing affordable
    assert max_capital(5, 0, [1, 2], [0, 0]) == 3          # fewer projects than k
    assert max_capital(1, 1, [5, 9], [1, 2]) == 6          # the best one is out of reach


def test_capital_random_against_brute():
    rng = random.Random(12)
    for _ in range(1500):
        n = rng.randint(0, 6)
        profits = [rng.randint(0, 6) for _ in range(n)]
        capital = [rng.randint(0, 10) for _ in range(n)]
        k, w = rng.randint(0, 4), rng.randint(0, 5)
        assert max_capital(k, w, profits, capital) == brute_capital(k, w, profits, capital)

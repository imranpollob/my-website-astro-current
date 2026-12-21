import itertools
import math
import random

from greedy import greedy_coins, most_tasks, pick_meetings

MEETINGS = {"A": (1, 9), "B": (2, 4), "C": (3, 5), "D": (6, 8), "E": (7, 11), "F": (10, 12)}


def fits(group):
    """No two meetings in the group clash (one may start when another ends)."""
    g = sorted(group, key=lambda m: m[1])
    return all(g[i + 1][0] >= g[i][1] for i in range(len(g) - 1))


def brute_meetings(meetings):
    best = 0
    for r in range(len(meetings) + 1):
        for group in itertools.combinations(meetings, r):
            if fits(group):
                best = max(best, r)
    return best


def brute_tasks(times, budget):
    return max(r for r in range(len(times) + 1)
               for group in itertools.combinations(times, r) if sum(group) <= budget)


def min_coins(coins, amount):
    best = [0] + [math.inf] * amount
    for a in range(1, amount + 1):
        best[a] = min((best[a - c] + 1 for c in coins if c <= a), default=math.inf)
    return best[amount]


def earliest_start(meetings):
    picked = []
    for s, e in sorted(meetings):
        if not picked or s >= picked[-1][1]:
            picked.append((s, e))
    return picked


# ---------- the example on the cards ----------

def test_walk_trace():
    m = MEETINGS
    order = sorted(m, key=lambda k: m[k][1])
    assert order == ["B", "C", "D", "A", "E", "F"]
    steps, free = [], None
    for k in order:
        s, e = m[k]
        if free is None or s >= free:
            steps.append((k, "lock", free)); free = e
        else:
            steps.append((k, "skip", free))
    assert steps == [("B", "lock", None), ("C", "skip", 4), ("D", "lock", 4),
                     ("A", "skip", 8), ("E", "skip", 8), ("F", "lock", 8)]
    assert pick_meetings(list(m.values())) == [(2, 4), (6, 8), (10, 12)]
    assert brute_meetings(list(m.values())) == 3


def test_earliest_start_trap():
    assert earliest_start(list(MEETINGS.values())) == [(1, 9), (10, 12)]


def test_exchange_example():
    m = MEETINGS
    other = [m["C"], m["D"], m["F"]]
    assert fits(other) and len(other) == brute_meetings(list(m.values()))
    swapped = [m["B"], m["D"], m["F"]]
    assert m["B"][1] <= m["C"][1] and fits(swapped)


def test_room_after_first_pick():
    # ending at 4 leaves 3 meetings that start after it; ending at 9 leaves 1
    m = list(MEETINGS.values())
    assert sum(s >= 4 for s, _ in m) == 3   # 6-8, 7-11, 10-12
    assert sum(s >= 9 for s, _ in m) == 1   # 10-12


def test_obvious_way_counts():
    assert 2 ** 6 == 64
    assert 2 ** 40 > 10 ** 12
    assert 10 ** 30_102 <= 2 ** 100_000 < 10 ** 30_103   # 30,103 digits
    assert round(100_000 * math.log2(100_000)) == 1_660_964


def test_coins():
    assert greedy_coins([1, 3, 4], 6) == [4, 1, 1]
    assert min_coins([1, 3, 4], 6) == 2
    assert greedy_coins([1, 5, 10, 25], 40) == [25, 10, 5]
    assert min_coins([1, 5, 10, 25], 40) == 3
    assert greedy_coins([1, 10, 25], 40) == [25, 10, 1, 1, 1, 1, 1]
    assert min_coins([1, 10, 25], 40) == 4


def test_tasks_trace():
    times, budget = [5, 2, 7, 1, 3], 10
    assert sorted(times) == [1, 2, 3, 5, 7]
    assert most_tasks(times, budget) == 3 == brute_tasks(times, budget)
    assert 1 + 2 + 3 == 6 and 6 + 5 > 10


# ---------- edges and random checks ----------

def test_edges():
    assert pick_meetings([]) == []
    assert pick_meetings([(1, 2)]) == [(1, 2)]
    assert pick_meetings([(1, 3), (3, 5)]) == [(1, 3), (3, 5)]   # touching fits
    assert pick_meetings([(1, 5), (2, 3), (4, 6)]) == [(2, 3), (4, 6)]
    assert most_tasks([], 5) == 0
    assert most_tasks([6], 5) == 0
    assert most_tasks([5], 5) == 1


def test_meetings_random_against_brute():
    rng = random.Random(1)
    for _ in range(3000):
        ms = []
        for _ in range(rng.randint(0, 9)):
            s = rng.randint(-10, 15)
            ms.append((s, s + rng.randint(1, 8)))
        got = pick_meetings(ms)
        assert fits(got) and all(g in ms for g in got)
        assert len(got) == brute_meetings(ms)


def test_tasks_random_against_brute():
    rng = random.Random(2)
    for _ in range(3000):
        times = [rng.randint(1, 12) for _ in range(rng.randint(0, 9))]
        budget = rng.randint(0, 40)
        assert most_tasks(times, budget) == brute_tasks(times, budget)


def test_greedy_coins_can_lose():
    # greedy coin change is always a valid payment, but not always the fewest coins
    rng = random.Random(3)
    worse = 0
    for _ in range(2000):
        coins = sorted({1, *rng.sample(range(2, 12), 2)})
        amount = rng.randint(1, 40)
        g = greedy_coins(coins, amount)
        assert sum(g) == amount and len(g) >= min_coins(coins, amount)
        worse += len(g) > min_coins(coins, amount)
    assert worse > 0

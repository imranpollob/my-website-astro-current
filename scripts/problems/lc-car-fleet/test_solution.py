import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solution import car_fleet, fleets_brute, fleets_stack, trace  # noqa: E402

RUNGS = [fleets_brute, fleets_stack, car_fleet]

# the short's example, in the order the sort card shows the input
TARGET = 24
POS = [12, 0, 18, 9, 16]
SPEED = [6, 4, 2, 3, 8]
NAME = dict(zip([18, 16, 12, 9, 0], "PQRST"))


def drive(target, pos, speed):
    """Exact oracle with no arrival-time shortcut: play the road, merging the earliest catch-up.

    Returns (number of fleets at the finish, list of (hour, mile) where each merge happened).
    """
    # groups from the front car to the last one: [mile, speed], all at time `now`
    groups = [[Fraction(p), s] for p, s in sorted(zip(pos, speed), reverse=True)]
    now, merges = Fraction(0), []
    while True:
        best = None
        for k in range(1, len(groups)):
            (fm, fs), (rm, rs) = groups[k - 1], groups[k]
            if rs > fs:
                dt = (fm - rm) / (rs - fs)
                if fm + fs * dt <= target and (best is None or dt < best[0]):
                    best = (dt, k)
        if best is None:
            return len(groups), merges
        dt, k = best
        for g in groups:
            g[0] += g[1] * dt
        now += dt
        assert groups[k][0] == groups[k - 1][0]
        merges.append((now, groups[k][0]))
        del groups[k]  # the front group is the slower one and keeps its speed


def neighbour_bug(target, pos, speed):
    """The bug on the Watch out card: compare with the single car just ahead."""
    fleets, previous = 0, 0
    for p, s in sorted(zip(pos, speed), reverse=True):
        hours = (target - p) / s
        if hours > previous:
            fleets += 1
        previous = hours
    return fleets


def test_official_examples():
    for f in RUNGS:
        assert f(12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]) == 3
        assert f(10, [3], [3]) == 1
        assert f(100, [0, 2, 4], [4, 2, 1]) == 1


def test_our_example():
    for f in RUNGS:
        assert f(TARGET, POS, SPEED) == 3
    fleets, merges = drive(TARGET, POS, SPEED)
    assert fleets == 3
    # Q catches P after a third of an hour, R catches them at mile 21 after 1.5 hours
    assert merges == [(Fraction(1, 3), Fraction(56, 3)), (Fraction(3, 2), 21)]
    assert [NAME[p] for p in POS] == ["R", "T", "P", "S", "Q"]  # the input order on the sort card


def test_hour_by_hour_drive():
    # the positions the problem card shows: a fleet moves with its front car
    expected = {
        1: [20, 20, 18, 12, 4],
        2: [22, 22, 22, 15, 8],
        3: [24, 24, 24, 18, 12],
        4: [24, 24, 24, 21, 16],
        5: [24, 24, 24, 24, 20],
        6: [24, 24, 24, 24, 24],
    }
    cars = sorted(zip(POS, SPEED), reverse=True)
    for hour, miles in expected.items():
        got, leader = [], TARGET
        for p, s in cars:
            leader = min(leader, p + s * hour)  # nobody passes the car ahead
            got.append(leader)
        assert got == miles, hour


def test_walk_trace():
    assert trace(TARGET, POS, SPEED) == [
        (18, 2, 3, "new", (3,)),
        (16, 8, 1, "join", (3,)),
        (12, 6, 2, "join", (3,)),
        (9, 3, 5, "new", (3, 5)),
        (0, 4, 6, "new", (3, 5, 6)),
    ]


def test_card_numbers():
    # brute card: the longest time ahead of each car, front to back
    hours = [(TARGET - p) / s for p, s in sorted(zip(POS, SPEED), reverse=True)]
    assert hours == [3, 1, 2, 5, 6]
    assert [max(hours[:i], default=0) for i in range(5)] == [0, 3, 3, 3, 5]
    assert sum(range(5)) == 10  # reads of a car ahead
    # think first: T is faster than S but would need 9 hours to close 9 miles
    assert (9 - 0) / (4 - 3) == 9 > (TARGET - 9) / 3
    # rules: two cars that meet exactly on the finish line are one fleet
    for f in RUNGS:
        assert f(24, [20, 16], [2, 4]) == 1
    assert drive(24, [20, 16], [2, 4]) == (1, [(2, 24)])


def test_watch_out_bug():
    assert neighbour_bug(TARGET, POS, SPEED) == 4
    assert car_fleet(TARGET, POS, SPEED) == 3


def test_edges():
    for f in RUNGS:
        assert f(1, [0], [1]) == 1
        assert f(1000000, [0], [1000000]) == 1
        assert f(10, [0, 1, 2], [1, 1, 1]) == 3  # same speed, never meet
        assert f(10, [2, 1, 0], [1, 2, 3]) == drive(10, [2, 1, 0], [1, 2, 3])[0]
        assert f(12, [6, 0], [1, 2]) == 1  # meet exactly at the finish
        assert f(12, [6, 0], [2, 3]) == 2


def test_float_near_ties():
    # the closest pairs of different arrival times the limits allow
    t = 1000000
    for pos, speed in [([0, 1], [1000000, 999999]), ([1, 0], [999999, 1000000]),
                       ([0, 1], [999999, 999998]), ([0, 500000], [999998, 499999])]:
        want = drive(t, pos, speed)[0]
        for f in RUNGS:
            assert f(t, pos, speed) == want, (pos, speed)
    rng = random.Random(5)
    for _ in range(20000):
        a, b = rng.randrange(t), rng.randrange(t)
        s = rng.randint(1, t)
        # a second car whose exact time is as close as integers allow to the first
        u = max(1, min(t, round((t - b) * s / (t - a)) + rng.choice([-1, 0, 1])))
        x, y = Fraction(t - a, s), Fraction(t - b, u)
        fx, fy = (t - a) / s, (t - b) / u
        assert (x < y, x == y) == (fx < fy, fx == fy)


def test_random_against_brute_and_exact_drive():
    rng = random.Random(11)
    ties = 0
    for _ in range(4000):
        target = rng.choice([3, 8, 12, 30, 1000000])
        n = rng.randint(1, min(9, target))
        pos = rng.sample(range(target), n)
        top = rng.choice([2, 5, 12, 1000000])
        speed = [rng.randint(1, top) for _ in range(n)]
        want = drive(target, pos, speed)[0]
        assert fleets_brute(target, pos, speed) == want
        assert fleets_stack(target, pos, speed) == want
        assert car_fleet(target, pos, speed) == want
        times = [Fraction(target - p, s) for p, s in zip(pos, speed)]
        ties += len(set(times)) < len(times)
    assert ties > 300  # equal arrival times really were exercised


class Counted:
    count = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, other):
        Counted.count += 1
        return self.v < other.v


def test_cost_numbers():
    n = 100000
    assert n * n == 10_000_000_000  # the two loops of the brute force
    Counted.count = 0
    pos = random.Random(1).sample(range(1000000), n)
    sorted(Counted(p) for p in pos)
    assert 1_400_000 < Counted.count < 2_000_000  # "under two million comparisons"

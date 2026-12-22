import random

from solution import (can_complete_circuit, can_complete_circuit_brute, can_complete_circuit_jump,
                      can_complete_circuit_no_total_bug, trace_brute, trace_drive, trace_jump, trace_pass)

RUNGS = [can_complete_circuit_brute, can_complete_circuit_jump, can_complete_circuit]

# our example: six stations
GAS = [5, 3, 1, 2, 7, 1]
COST = [3, 2, 5, 3, 2, 3]
NET = [2, 1, -4, -1, 5, -2]
# the watch-out example: the pump at station four gives five instead of seven
GAS_SHORT = [5, 3, 1, 2, 5, 1]


def valid_starts(gas, cost):
    """Straight from the statement: empty tank, fill at each station, never go below zero for n roads."""
    n, out = len(gas), []
    for s in range(n):
        tank, ok = 0, True
        for k in range(n):
            tank += gas[(s + k) % n]
            tank -= cost[(s + k) % n]
            ok = ok and tank >= 0
        if ok:
            out.append(s)
    return out


def check(gas, cost):
    # the official inputs promise one answer at most; on other inputs every rung gives the smallest valid start
    starts = valid_starts(gas, cost)
    want = starts[0] if starts else -1
    for f in RUNGS:
        assert f(list(gas), list(cost)) == want, (f.__name__, gas, cost)
    return want


def test_official_examples():
    assert check([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]) == 3
    assert check([2, 3, 4], [3, 4, 3]) == -1


def test_our_example():
    assert [g - c for g, c in zip(GAS, COST)] == NET
    assert sum(NET) == 1
    assert valid_starts(GAS, COST) == [4]          # the only one, as the problem promises
    assert check(GAS, COST) == 4


def test_drive_traces_shown():
    assert [t for _, t in trace_drive(GAS, COST, 4)] == [5, 3, 5, 6, 2, 1]
    assert [i for i, _ in trace_drive(GAS, COST, 4)] == [4, 5, 0, 1, 2, 3]
    assert trace_drive(GAS, COST, 0) == [(0, 2), (1, 3), (2, -1)]
    assert [(s, [t for _, t in legs]) for s, legs in trace_brute(GAS, COST)] == [
        (0, [2, 3, -1]), (1, [1, -3]), (2, [-4]), (3, [-1]), (4, [5, 3, 5, 6, 2, 1])]
    assert sum(len(legs) for _, legs in trace_brute(GAS, COST)) == 13
    assert [s for s, _ in trace_jump(GAS, COST)] == [0, 3, 4]
    assert sum(len(legs) for _, legs in trace_jump(GAS, COST)) == 10


def test_pass_trace_shown():
    ev = trace_pass(GAS, COST)
    assert [e[1] for e in ev] == NET
    assert [e[2] for e in ev] == [2, 3, -1, -1, 5, 3]      # tank before any reset
    assert [e[3] for e in ev] == [2, 3, -1, -2, 3, 1]      # total
    assert [e[4] for e in ev] == [0, 0, 3, 4, 4, 4]        # start
    assert [e[5] for e in ev] == [False, False, True, True, False, False]


def test_wrap_picture():
    assert sum(NET[0:3]) == -1 and sum(NET[3:4]) == -1 and sum(NET[0:4]) == -2 and sum(NET[4:]) == 3
    legs = trace_drive(GAS, COST, 4)
    assert min(t for i, t in legs if i < 4) == 1 == sum(NET)


def test_watch_out():
    assert sum(g - c for g, c in zip(GAS_SHORT, COST)) == -1
    assert check(GAS_SHORT, COST) == -1
    assert can_complete_circuit_no_total_bug(GAS_SHORT, COST) == 4
    assert [t for _, t in trace_drive(GAS_SHORT, COST, 4)] == [3, 1, 3, 4, 0, -1]


def test_edge_cases():
    assert check([5], [4]) == 0
    assert check([4], [5]) == -1
    assert check([0], [0]) == 0
    assert check([3, 3, 3], [3, 3, 3]) == 0            # nothing to spare anywhere
    assert check([2, 0], [1, 1]) == 0                  # totals equal, arrives home with exactly zero
    assert check([0, 2], [1, 1]) == 1                  # the last station
    assert check([3, 0, 0], [1, 1, 1]) == 0
    assert check([1, 1, 1], [1, 1, 2]) == -1           # the last road empties the tank
    assert can_complete_circuit_no_total_bug([1, 1, 1], [1, 1, 2]) == 3   # past the end
    assert check([10 ** 4, 0], [0, 10 ** 4]) == 0


def test_worst_case_count():
    # every pump matches its road except the last one, so every try runs to the end and fails
    for n in (1, 2, 7, 50):
        gas, cost = [1] * n, [1] * (n - 1) + [2]
        assert sum(len(legs) for _, legs in trace_brute(gas, cost)) == n * (n + 1) // 2
    assert 100_000 * 100_001 // 2 == 5_000_050_000     # about five billion


def test_random_against_statement():
    rng = random.Random(134)
    found = {True: 0, False: 0}
    for _ in range(20_000):
        n = rng.randint(1, 9)
        hi = rng.choice([1, 3, 9, 10_000])
        gas = [rng.randint(0, hi) for _ in range(n)]
        cost = [rng.randint(0, hi) for _ in range(n)]
        want = check(gas, cost)
        total = sum(gas) - sum(cost)
        assert (want >= 0) == (total >= 0)              # a loop exists exactly when the total is not negative
        found[want >= 0] += 1
        jump = trace_jump(gas, cost)
        assert sum(len(legs) for _, legs in jump) <= 2 * n
        # a failed stretch rules out every start inside it, at the same road or sooner
        for s, legs in trace_brute(gas, cost):
            if legs[-1][1] < 0:
                for later in range(1, len(legs)):
                    assert len(trace_drive(gas, cost, legs[later][0])) <= len(legs) - later
        # driving the stations before the answer, the tank never drops below the total
        if want > 0:
            assert all(t >= total for i, t in trace_drive(gas, cost, want) if i < want)
    assert min(found.values()) > 1000

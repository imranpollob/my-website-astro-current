"""Gas Station (LeetCode 134): every rung as its own function."""


def drive(gas, cost, start):
    """Drive one loop from start. Count the roads crossed before running dry (all of them: n)."""
    n = len(gas)
    tank = 0
    for step in range(n):
        i = (start + step) % n
        tank += gas[i] - cost[i]
        if tank < 0:
            return step
    return n


def can_complete_circuit_brute(gas, cost):
    """The plain way: try every station as the start."""
    n = len(gas)
    for start in range(n):
        if drive(gas, cost, start) == n:
            return start
    return -1


def can_complete_circuit_jump(gas, cost):
    """Better: after running dry, skip every station just passed."""
    n = len(gas)
    start = 0
    while start < n:
        crossed = drive(gas, cost, start)
        if crossed == n:
            return start
        start += crossed + 1
    return -1


def can_complete_circuit(gas, cost):
    total = 0
    tank = 0
    start = 0
    for i in range(len(gas)):
        diff = gas[i] - cost[i]
        total += diff
        tank += diff
        if tank < 0:
            start = i + 1
            tank = 0
    return start if total >= 0 else -1


def can_complete_circuit_no_total_bug(gas, cost):
    """The bug: never checks the total, so it names a start even when no loop is possible."""
    tank = 0
    start = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start = i + 1
            tank = 0
    return start


def trace_drive(gas, cost, start):
    """One try from start: (station, tank after its road), stopping at the road that empties the tank."""
    n = len(gas)
    tank, legs = 0, []
    for step in range(n):
        i = (start + step) % n
        tank += gas[i] - cost[i]
        legs.append((i, tank))
        if tank < 0:
            break
    return legs


def trace_brute(gas, cost):
    """Every try of the plain way: (start, legs)."""
    tries = []
    for start in range(len(gas)):
        legs = trace_drive(gas, cost, start)
        tries.append((start, legs))
        if legs[-1][1] >= 0:
            break
    return tries


def trace_jump(gas, cost):
    """Every try when failed stretches are skipped: (start, legs)."""
    tries, start = [], 0
    while start < len(gas):
        legs = trace_drive(gas, cost, start)
        tries.append((start, legs))
        if legs[-1][1] >= 0:
            break
        start += len(legs)
    return tries


def trace_pass(gas, cost):
    """One event per station in the single pass: (station, diff, tank before any reset, total, start after, reset)."""
    total = tank = start = 0
    events = []
    for i in range(len(gas)):
        diff = gas[i] - cost[i]
        total += diff
        tank += diff
        shown = tank
        reset = tank < 0
        if reset:
            start = i + 1
            tank = 0
        events.append((i, diff, shown, total, start, reset))
    return events

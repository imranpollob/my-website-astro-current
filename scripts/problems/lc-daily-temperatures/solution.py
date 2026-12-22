"""LeetCode 739, Daily Temperatures: every rung as its own function, plus the traces the figures draw."""


def daily_temperatures_scan(temps):
    wait = [0] * len(temps)
    for i, t in enumerate(temps):
        for j in range(i + 1, len(temps)):
            if temps[j] > t:
                wait[i] = j - i
                break
    return wait


def daily_temperatures(temps):
    wait = [0] * len(temps)
    stack = []
    for today, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            day = stack.pop()
            wait[day] = today - day
        stack.append(today)
    return wait


def daily_temperatures_jumps(temps):
    n = len(temps)
    wait = [0] * n
    for i in range(n - 2, -1, -1):
        t, j = temps[i], i + 1
        while temps[j] <= t and wait[j] > 0:
            j += wait[j]
        if temps[j] > t:
            wait[i] = j - i
    return wait


# ---------- traces and counts (used by the tests and the figures) ----------
def scan_visits(temps):
    """For each day, the later days the plain scan looks at, in order."""
    out = []
    for i, t in enumerate(temps):
        seen = []
        for j in range(i + 1, len(temps)):
            seen.append(j)
            if temps[j] > t:
                break
        out.append(seen)
    return out


def stack_events(temps):
    """('push', day) and ('pop', day, today) in the order the stack solution does them."""
    events, stack = [], []
    for today, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            events.append(("pop", stack.pop(), today))
        stack.append(today)
        events.append(("push", today))
    return events


def jump_visits(temps):
    """For each day, the later days the jumping version looks at, in order."""
    n = len(temps)
    wait = [0] * n
    out = [[] for _ in range(n)]
    for i in range(n - 2, -1, -1):
        t, j = temps[i], i + 1
        out[i].append(j)
        while temps[j] <= t and wait[j] > 0:
            j += wait[j]
            out[i].append(j)
        if temps[j] > t:
            wait[i] = j - i
    return out

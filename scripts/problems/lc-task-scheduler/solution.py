"""LeetCode 621, Task Scheduler. Every rung of the short as its own function.

A schedule is a list with one entry per interval: a task letter, or None when idle.
"""
from collections import Counter, deque
from heapq import heapify, heappop, heappush


def first_ready_schedule(tasks, n):
    """The wrong shortcut: always run the first ready letter in ABC order."""
    left = Counter(tasks)
    ready_at = dict.fromkeys(left, 1)
    schedule = []
    while left:
        tick = len(schedule) + 1
        ready = sorted(t for t in left if ready_at[t] <= tick)
        if not ready:
            schedule.append(None)
            continue
        task = ready[0]
        schedule.append(task)
        ready_at[task] = tick + n + 1
        left[task] -= 1
        if not left[task]:
            del left[task]
    return schedule


def least_interval_every_choice(tasks, n, stats=None):
    """The obvious correct way: try every ready letter at every interval."""
    def best(left, wait):
        if stats is not None:
            stats["calls"] += 1
            stats["states"].add((left, wait))
        if not any(left):
            return 0
        rest = tuple(max(w - 1, 0) for w in wait)
        ready = [i for i in range(len(left)) if left[i] and not wait[i]]
        if not ready:
            return 1 + best(left, rest)
        return 1 + min(
            best(left[:i] + (left[i] - 1,) + left[i + 1:],
                 rest[:i] + (n,) + rest[i + 1:])
            for i in ready)

    counts = tuple(c for _, c in sorted(Counter(tasks).items()))
    return best(counts, (0,) * len(counts))


def least_interval_heap(tasks, n):
    counts = Counter(tasks).values()
    ready = [-c for c in counts]
    heapify(ready)
    cooling = deque()  # (back_at, left)
    tick = 0
    while ready or cooling:
        tick += 1
        if cooling and cooling[0][0] == tick:
            heappush(ready, cooling.popleft()[1])
        if ready:
            left = heappop(ready) + 1
            if left:
                cooling.append((tick + n + 1, left))
    return tick


def heap_trace(tasks, n):
    """The heap rung with letters kept, one record per interval. Ties go to ABC order."""
    ready = [(-c, t) for t, c in Counter(tasks).items()]
    heapify(ready)
    cooling = deque()  # (back_at, -left, letter)
    records = []
    tick = 0
    while ready or cooling:
        tick += 1
        back = None
        if cooling and cooling[0][0] == tick:
            _, left, back = cooling.popleft()
            heappush(ready, (left, back))
        ran = None
        if ready:
            left, ran = heappop(ready)
            if left + 1:
                cooling.append((tick + n + 1, left + 1, ran))
        records.append({
            "tick": tick,
            "back": back,
            "ran": ran,
            "ready": [(t, -c) for c, t in sorted(ready)],
            "cooling": [(t, -c, at) for at, c, t in cooling],
        })
    return records


def least_interval(tasks, n):
    counts = Counter(tasks).values()
    most = max(counts)
    tied = sum(c == most for c in counts)
    frame = (most - 1) * (n + 1) + tied
    return max(len(tasks), frame)

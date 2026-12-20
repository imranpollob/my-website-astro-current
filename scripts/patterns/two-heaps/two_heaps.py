"""Two heaps: the running median of a stream, and maximize capital.

small is a max heap of the smaller half. Python's heapq only has a min heap,
so small stores every number negated: -small[0] is its largest number.
large is a min heap of the larger half: large[0] is its smallest number.
"""
from heapq import heappush, heappop, heapify


def add(small, large, num):
    if not small or num <= -small[0]:
        heappush(small, -num)
    else:
        heappush(large, num)
    if len(small) > len(large) + 1:
        heappush(large, -heappop(small))
    elif len(large) > len(small) + 1:
        heappush(small, -heappop(large))


def median(small, large):
    if len(small) > len(large):
        return -small[0]
    if len(large) > len(small):
        return large[0]
    return (-small[0] + large[0]) / 2


def running_medians(stream):
    small, large = [], []
    out = []
    for num in stream:
        add(small, large, num)
        out.append(median(small, large))
    return out


def max_capital(k, w, profits, capital):
    locked = list(zip(capital, profits))
    heapify(locked)
    ready = []
    for _ in range(k):
        while locked and locked[0][0] <= w:
            cost, profit = heappop(locked)
            heappush(ready, -profit)
        if not ready:
            break
        w -= heappop(ready)
    return w


# ---------- traces for the figures (tested in test_two_heaps.py) ----------

def trace(stream):
    """Per arrival: (num, side, moved, left numbers, right numbers, median).
    side is "L" or "R"; moved is None, ("L>R", value) or ("R>L", value)."""
    small, large, out = [], [], []
    for num in stream:
        side = "L" if (not small or num <= -small[0]) else "R"
        before_s, before_l = len(small), len(large)
        add(small, large, num)
        moved = None
        if side == "L" and len(small) == before_s:          # pushed left, then its top went right
            moved = ("L>R", large[0])
        elif side == "R" and len(large) == before_l:        # pushed right, then its top went left
            moved = ("R>L", -small[0])
        out.append((num, side, moved, sorted(-v for v in small), sorted(large), median(small, large)))
    return out


def capital_trace(k, w, profits, capital):
    """Per round: (capital before, projects unlocked as (cost, profit), profit taken, capital after)."""
    locked = list(zip(capital, profits))
    heapify(locked)
    ready, rounds = [], []
    for _ in range(k):
        unlocked = []
        while locked and locked[0][0] <= w:
            cost, profit = heappop(locked)
            heappush(ready, -profit)
            unlocked.append((cost, profit))
        if not ready:
            break
        best = -heappop(ready)
        rounds.append((w, unlocked, best, w + best))
        w += best
    return rounds

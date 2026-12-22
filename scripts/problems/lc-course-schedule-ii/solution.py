"""Course Schedule II (LeetCode 210): every rung of the short, each a real solution.

n courses are numbered 0 to n - 1. A pair [a, b] means course a needs course b first.
Return the courses in an order that puts every course after the ones it needs. Any such
order is accepted. Return [] when no order exists, that is, when courses wait on each
other in a loop.
"""
import sys
from collections import deque

sys.setrecursionlimit(10_000)      # rung 3 goes one call deeper for each course in a chain


def find_order_rounds(n, pairs):
    """Rung 1, the obvious way: each round reads every pair, then takes the lowest free course."""
    order, taken = [], [False] * n
    while len(order) < n:
        blocked = [False] * n
        for a, b in pairs:
            if not taken[b]:
                blocked[a] = True
        free = next((c for c in range(n) if not taken[c] and not blocked[c]), None)
        if free is None:
            return []
        order.append(free)
        taken[free] = True
    return order


# Rung 2: count what each course still waits for, and take courses at zero.
def find_order(n, pairs):
    after = [[] for _ in range(n)]
    need = [0] * n
    for a, b in pairs:
        after[b].append(a)
        need[a] += 1
    ready = deque(c for c in range(n)
                  if need[c] == 0)
    order = []
    while ready:
        c = ready.popleft()
        order.append(c)
        for nxt in after[c]:
            need[nxt] -= 1
            if need[nxt] == 0:
                ready.append(nxt)
    return order if len(order) == n else []


# Rung 3, a second way: depth-first search. A course is written after everything it needs.
def find_order_dfs(n, pairs):
    needs = [[] for _ in range(n)]
    for a, b in pairs:
        needs[a].append(b)
    order = []
    state = [0] * n                # 0 new, 1 on the trail, 2 done

    def visit(c):
        if state[c] == 1:
            return False
        if state[c] == 2:
            return True
        state[c] = 1
        for b in needs[c]:
            if not visit(b):
                return False
        state[c] = 2
        order.append(c)
        return True

    for c in range(n):
        if not visit(c):
            return []
    return order


# ---------- the example on the cards (used by the tests and figures.py) ----------
N = 6
PAIRS = [[1, 4], [5, 4], [3, 1], [3, 5], [0, 3], [0, 2]]
LOOP_PAIR = [5, 3]                  # one more rule: course 5 needs course 3, which already needs course 5
PAIRS_LOOP = PAIRS + [LOOP_PAIR]


def rounds_trace(n, pairs):
    """For each round of rung 1: (courses taken before it, [does pair i block its course], blocked, course taken)."""
    order, rounds = [], []
    while len(order) < n:
        blocks = [b not in order for a, b in pairs]
        blocked = sorted({a for (a, b), x in zip(pairs, blocks) if x and a not in order})
        free = next((c for c in range(n) if c not in order and c not in blocked), None)
        rounds.append((list(order), blocks, blocked, free))
        if free is None:
            break
        order.append(free)
    return rounds


def kahn_trace(n, pairs):
    """Events of rung 2: ('start', counts, ready), then per take
    ('take', c, [(course, new_count, joined)], ready after)."""
    after = [[] for _ in range(n)]
    need = [0] * n
    for a, b in pairs:
        after[b].append(a)
        need[a] += 1
    ready = deque(c for c in range(n) if need[c] == 0)
    events = [("start", list(need), list(ready))]
    while ready:
        c = ready.popleft()
        drops = []
        for nxt in after[c]:
            need[nxt] -= 1
            drops.append((nxt, need[nxt], need[nxt] == 0))
            if need[nxt] == 0:
                ready.append(nxt)
        events.append(("take", c, drops, list(ready)))
    return events


def dfs_trace(n, pairs):
    """Events of rung 3: ('enter', course, from), ('write', course), and ('loop', course, from) at the end."""
    needs = [[] for _ in range(n)]
    for a, b in pairs:
        needs[a].append(b)
    state, events = [0] * n, []

    def visit(c, parent):
        if state[c] == 1:
            events.append(("loop", c, parent))
            return False
        if state[c] == 2:
            return True
        state[c] = 1
        events.append(("enter", c, parent))
        for b in needs[c]:
            if not visit(b, c):
                return False
        state[c] = 2
        events.append(("write", c))
        return True

    for c in range(n):
        if not visit(c, None):
            break
    return events

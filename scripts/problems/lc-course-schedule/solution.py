"""Course Schedule (LeetCode 207): every rung of the short, each a real solution.

n courses are numbered 0 to n - 1. A pair [a, b] means course a needs course b first.
Return True when all the courses can be finished, that is, when no course waits on
itself through a loop of needs.
"""
from collections import deque


def _walk(needs, start):
    """Follow what `start` needs, and what those need. Returns the courses met, in order, and whether the
    trail came back to `start`."""
    seen, order = set(), []
    stack = list(needs[start])
    while stack:
        c = stack.pop()
        if c == start:
            return order, True
        if c not in seen:
            seen.add(c)
            order.append(c)
            stack.extend(needs[c])
    return order, False


def can_finish_walks(n, pairs):
    """Rung 1, the obvious way: from every course, follow what it needs. Come back to it, and it is a loop."""
    needs = [[] for _ in range(n)]
    for a, b in pairs:
        needs[a].append(b)
    return not any(_walk(needs, start)[1] for start in range(n))


# Rung 2: count what each course still waits for, and take courses at zero.
def can_finish(n, pairs):
    after = [[] for _ in range(n)]
    need = [0] * n
    for a, b in pairs:
        after[b].append(a)
        need[a] += 1
    ready = deque(c for c in range(n)
                  if need[c] == 0)
    taken = 0
    while ready:
        c = ready.popleft()
        taken += 1
        for nxt in after[c]:
            need[nxt] -= 1
            if need[nxt] == 0:
                ready.append(nxt)
    return taken == n


# ---------- the example on the cards (used by the tests and figures.py) ----------
N = 7
PAIRS = [[0, 2], [4, 2], [1, 4], [1, 0], [5, 1], [3, 5]]     # course 6 is in no pair
LOOP_PAIR = [1, 5]                       # one more rule: course 1 needs course 5, which already needs course 1
PAIRS_LOOP = PAIRS + [LOOP_PAIR]


def walk_trace(n, pairs, start):
    """The courses the rung's walk meets from `start`, in order, and whether it comes back to `start`."""
    needs = [[] for _ in range(n)]
    for a, b in pairs:
        needs[a].append(b)
    return _walk(needs, start)


def walk_totals(n, pairs):
    """For the cost card: for every start course, how many courses its walk visits, and the total."""
    per = []
    for s in range(n):
        order, _ = walk_trace(n, pairs, s)
        per.append(len(order))
    return per, sum(per)


def kahn_trace(n, pairs):
    """Events of the walk: ('start', counts, queue), then per take
    ('take', c, [(course, new_count, joined)], queue after)."""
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


def leftover(n, pairs):
    """The courses never taken, and their counts when the queue runs dry."""
    ev = kahn_trace(n, pairs)
    taken = [e[1] for e in ev[1:]]
    need = list(ev[0][1])
    for e in ev[1:]:
        for c, v, _ in e[2]:
            need[c] = v
    return [c for c in range(n) if c not in taken], need

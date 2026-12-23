"""One slow client, with a blocking send loop and with a bounded buffer per client.

Toy model, all times made up, in microseconds. Update i arrives at i * 200 (5,000 a
second) and touches account i % 500. Client c watches account c % 500, so each update
matches 20 clients and each client gets exactly 10 updates a second.

Blocking: one sender writes to each matching client in turn. A write to a healthy
client returns in 1 us. A write to the slow client waits 200,000 us for room.

Bounded: the sender only appends to the client's own buffer (1 us). Each client's
own writer drains that buffer. A client with BUFFER_LIMIT updates waiting is cut off.
"""
from collections import deque

from _facts import BUFFER_LIMIT, CLIENTS, MATCHES_PER_CLIENT_PER_SECOND, UPDATES_PER_SECOND

ACCOUNTS = 500
GAP = 1_000_000 // UPDATES_PER_SECOND
FAST, SLOW_WRITE = 1, 200_000
SLOW = 2                                             # one client, early in its account's list

watchers = [[c for c in range(CLIENTS) if c % ACCOUNTS == a] for a in range(ACCOUNTS)]
assert all(len(w) == 20 for w in watchers)
assert UPDATES_PER_SECOND // ACCOUNTS == MATCHES_PER_CLIENT_PER_SECOND


def blocking(seconds, slow):
    """Latest delivery to a healthy client, for updates arriving in each second."""
    now, late = 0, {}
    for i in range(seconds * UPDATES_PER_SECOND):
        at = i * GAP
        now = max(now, at)
        for c in watchers[i % ACCOUNTS]:
            if c == slow:
                now += SLOW_WRITE
            else:
                now += FAST
                s = at // 1_000_000 + 1
                late[s] = max(late.get(s, 0), now - at)
    return late


def bounded(seconds, slow):
    """(worst lateness of a healthy client, cut off time, slow buffer at each 2 s)."""
    now, worst = 0, 0
    free = [0] * CLIENTS                             # when each client's writer is free
    waiting = deque()                                # done times of the slow client's buffer
    cut_off, sizes, got = None, {}, 0
    for i in range(seconds * UPDATES_PER_SECOND):
        at = i * GAP
        now = max(now, at)
        second, rest = divmod(at, 1_000_000)
        if rest == 0 and second and second % 2 == 0:
            while waiting and waiting[0] <= at:
                waiting.popleft()
            sizes[second] = len(waiting)
        for c in watchers[i % ACCOUNTS]:
            if c == slow:
                if cut_off is not None:
                    continue
                while waiting and waiting[0] <= now:
                    waiting.popleft()
                if len(waiting) >= BUFFER_LIMIT:
                    cut_off = now
                    continue
                now += FAST
                free[c] = max(free[c], now) + SLOW_WRITE
                waiting.append(free[c])
                got += 1
            else:
                now += FAST
                free[c] = max(free[c], now) + FAST
                worst = max(worst, free[c] - at)
    return worst, cut_off, sizes


block = blocking(10, SLOW)
healthy = blocking(10, None)
late2, late6, late10 = (round(block[s] / 1e6) for s in (2, 6, 10))
assert max(healthy.values()) < 100                   # without the slow one: microseconds
assert (late2, late6, late10) == (2, 7, 11)          # "about eleven seconds late"

with_slow, cut, sizes = bounded(16, SLOW)
without_slow, cut_none, _ = bounded(16, None)
assert cut_none is None
assert with_slow == without_slow < 1_000             # healthy clients are not affected at all
assert round(cut / 1e6) == 10                        # "after ten seconds"
assert [round(sizes[s] / 10) for s in (2, 4, 6, 8, 10)] == [1, 2, 3, 4, 5]   # fills over ten seconds

print(f"slow client write us {SLOW_WRITE}")
print(f"slow client takes per second {1_000_000 // SLOW_WRITE}")
print(f"slow client gets per second {MATCHES_PER_CLIENT_PER_SECOND}")
print(f"watchers per update {len(watchers[0])}")
print(f"blocking others late seconds {late2} {late6} {late10}")
print(f"blocking healthy worst us {max(healthy.values())}")
print(f"buffer limit {BUFFER_LIMIT}")
print("slow buffer " + " ".join(str(sizes[s]) for s in (2, 4, 6, 8, 10)))
print(f"cut off at seconds {round(cut / 1e6)}")
print(f"healthy worst us with slow {with_slow}")
print(f"healthy worst us without slow {without_slow}")

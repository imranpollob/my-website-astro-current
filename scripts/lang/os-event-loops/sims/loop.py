"""A toy event loop over 10,000 simulated connections.

The toy kernel keeps an interest list and a ready list, as epoll(7) describes. The loop sleeps until
something is ready, handles only those, and waits again. Times are toy values.
"""
import random

from _toy import CONNS, HOOK_TALKERS

rng = random.Random(7)
SECONDS = 10
MESSAGES = 500
HANDLE_MS = 0.1


class ToyKernel:
    def __init__(self, arrivals):
        self.interest = set(range(CONNS))
        self.arrivals = sorted(arrivals)          # (time_ms, connection)
        self.next = 0
        self.inbox = {}

    def wait(self, now):
        """Return (time, ready connections). Sleeps (moves time on) if nothing is ready."""
        if not self.inbox and self.next < len(self.arrivals):
            now = max(now, self.arrivals[self.next][0])
        while self.next < len(self.arrivals) and self.arrivals[self.next][0] <= now:
            _, c = self.arrivals[self.next]
            assert c in self.interest
            self.inbox.setdefault(c, []).append(self.next)
            self.next += 1
        return now, list(self.inbox)


arrivals = [(rng.uniform(0, SECONDS * 1000), rng.randrange(CONNS)) for _ in range(MESSAGES)]
kernel = ToyKernel(arrivals)
now, busy, handled, touched, wakes = 0.0, 0.0, [], 0, 0
while len(handled) < MESSAGES:
    now, ready = kernel.wait(now)
    assert ready                                   # it only wakes when there is news
    wakes += 1
    for c in ready:
        for msg in kernel.inbox.pop(c):
            handled.append(msg)
            now += HANDLE_MS
            busy += HANDLE_MS
        touched += 1
asleep = 100 * (1 - busy / max(now, SECONDS * 1000))
assert sorted(handled) == list(range(MESSAGES))    # every message handled exactly once
assert touched <= MESSAGES and asleep > 99

# one quiet moment: three connections have news. Asking each in turn costs one call per connection.
talkers = sorted(rng.sample(range(CONNS), HOOK_TALKERS))
asks_in_turn = CONNS
found_in_turn = sum(1 for c in range(CONNS) if c in set(talkers))
ready_returned = len(talkers)
assert found_in_turn == HOOK_TALKERS == ready_returned

print(f"connections {CONNS}")
print(f"messages {MESSAGES} seconds {SECONDS}")
print(f"loop_threads 1 thread_per_connection_threads {CONNS}")
print(f"asleep_percent {asleep:.2f}")
print(f"connections_touched {touched} of {CONNS} wakes {wakes}")
print(f"one_round_asks {asks_in_turn} found {found_in_turn}")
print(f"ready_list_returns {ready_returned}")

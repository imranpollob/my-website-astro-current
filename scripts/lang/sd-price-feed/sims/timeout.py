"""A healthy source for a quiet coin, about one trade a second, over a toy hour: how often a timeout would
drop it by mistake, with and without a one second heartbeat. A dead source is noticed after the timeout."""
import random

from _facts import COINBASE_HEARTBEAT_S, TIMEOUT_S

rng = random.Random(7)
t, trades = 0.0, []
while t < 3600:
    t += rng.expovariate(1.0)                   # a trade about once a second, sometimes a long lull
    trades.append(t)
beats = [i * COINBASE_HEARTBEAT_S for i in range(1, 3601)]


def drops(times, limit):
    return sum(b - a > limit for a, b in zip(times, times[1:]))


bare = {s: drops(trades, s) for s in (1, TIMEOUT_S, 10)}
with_beats = {s: drops(sorted(trades + beats), s) for s in (1, TIMEOUT_S, 10)}
assert bare[1] > bare[TIMEOUT_S] > bare[10]
assert with_beats == {1: 0, TIMEOUT_S: 0, 10: 0}
for s in bare:
    print(f"timeout {s} s: false drops an hour without heartbeat {bare[s]} with {with_beats[s]}")

"""Group commit in a toy model: one flush takes a fixed time, commits arrive meanwhile."""
import random

FLUSH_MS = 4.0
N = 1000

rng = random.Random(7)
t, arrivals = 0.0, []
for _ in range(N):
    t += rng.expovariate(1.0)  # about one commit every millisecond
    arrivals.append(t)


def alone(arrivals):
    """Each commit gets its own flush, one after the other."""
    free, acks = 0.0, []
    for a in arrivals:
        free = max(free, a) + FLUSH_MS
        acks.append(free)
    return len(arrivals), acks


def grouped(arrivals):
    """When the log is free, one flush takes every commit that is waiting."""
    free, i, flushes, acks, sizes = 0.0, 0, 0, [], []
    while i < len(arrivals):
        start = max(free, arrivals[i])
        j = i
        while j < len(arrivals) and arrivals[j] <= start:
            j += 1
        free = start + FLUSH_MS
        flushes += 1
        sizes.append(j - i)
        acks += [free] * (j - i)
        i = j
    return flushes, acks, sizes


f1, a1 = alone(arrivals)
f2, a2, sizes = grouped(arrivals)
assert all(ack >= arr + FLUSH_MS for ack, arr in zip(a1, arrivals))
assert all(ack >= arr + FLUSH_MS for ack, arr in zip(a2, arrivals)), "nobody is told saved before a flush"
assert f1 == N and f2 < N / 3

# The card's small picture: four commits arrive while one flush is running.
small = [0.0, 1.0, 2.0, 3.0, 3.5]
assert grouped(small)[2] == [1, 4]

print("commits", N)
print("flushes, one per commit", f1)
print("flushes, grouped", f2)
print("largest group", max(sizes))
print("toy last reply ms, one per commit", round(a1[-1]))
print("toy last reply ms, grouped", round(a2[-1]))

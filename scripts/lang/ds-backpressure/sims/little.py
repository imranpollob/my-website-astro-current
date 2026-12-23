"""Little's law: average number inside = arrival rate x average time inside."""
import random

# the card's arithmetic: ten a second, half a second each, five inside
assert 10 * 0.5 == 5
print("10 a second x 0.5 s inside = 5 inside")
assert 50 / 10 == 5
print("50 inside at 10 a second = 5 s each")

# check it on a random run that starts and ends empty: it holds exactly
rng = random.Random(7)
t, free, spans = 0.0, 0.0, []
for _ in range(20000):
    t += rng.expovariate(10)
    start = max(t, free)
    free = start + rng.expovariate(12)
    spans.append((t, free))
events = sorted([(a, 1) for a, _ in spans] + [(d, -1) for _, d in spans])
area, n, last = 0.0, 0, 0.0
for at, step in events:
    area += n * (at - last)
    n, last = n + step, at
T = last
L = area / T
lam = len(spans) / T
W = sum(d - a for a, d in spans) / len(spans)
print(f"random run: L = {L:.3f}, rate x W = {lam * W:.3f}")
assert abs(L - lam * W) < 1e-9

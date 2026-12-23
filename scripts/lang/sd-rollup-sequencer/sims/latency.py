"""Toy soft confirmation: network there, wait for the next 200 ms round, run, network back.
All delays are made up."""
import random

rng = random.Random(7)
ROUND, NET, RUN = 0.2, 0.04, 0.001
times = []
for _ in range(100_000):
    arrive = rng.uniform(0, 1000) + NET
    done = (int(arrive / ROUND) + 1) * ROUND + RUN
    times.append(done + NET - (arrive - NET))
times.sort()
p50, p99, worst = (times[len(times) // 2], times[len(times) * 99 // 100], times[-1])
assert worst < 1 / 3                     # "within a third of a second"
print(f"soft ms p50 {p50 * 1000:.0f}")
print(f"soft ms p99 {p99 * 1000:.0f}")
print(f"soft ms worst {worst * 1000:.0f}")

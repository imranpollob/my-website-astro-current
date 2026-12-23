"""Waiting-bound work: each job computes a little, then waits on a disk or the network. Toy model."""
from _sched import CORES, run

WORK, WAIT = 20, 980
assert 45 <= WAIT / WORK <= 55                                     # "waits about fifty times as long"
COUNTS = [1, 4, 8, 40, 100, 200, 400]
R = {n: run(n, work=WORK, wait=WAIT) for n in COUNTS}
SPEED = {n: R[n]["rate"] / R[1]["rate"] for n in COUNTS}

assert 38 < SPEED[40] < 40                                         # "forty did about thirty nine times"
assert 96 < SPEED[200] < 106                                       # "two hundred about a hundred times"
assert all(SPEED[a] < SPEED[b] for a, b in zip(COUNTS, COUNTS[1:]) if b <= 200)   # keeps gaining
assert SPEED[40] > 9 * SPEED[CORES]                                # far past the core count

for n in COUNTS:
    print(f"threads {n} speedup {SPEED[n]:.1f}")

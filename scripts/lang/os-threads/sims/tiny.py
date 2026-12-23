"""Tiny jobs behind one queue lock: a preempted holder, and taking a batch per visit. Toy model."""
from _sched import CORES, JOBS, run

TINY, BATCH = 4, 32
COUNTS = [1, 4, 8, 40]
one = run(1, work=TINY)["rate"]
plain = {n: run(n, work=TINY) for n in COUNTS}
batched = {n: run(n, work=TINY, batch=BATCH) for n in COUNTS}

assert plain[8]["rate"] / one < 1.1                  # "eight threads did barely more than one"
assert plain[CORES]["rate"] / one > 3.9              # it is the extra threads that do it
assert plain[8]["lock_sleeps"] > 0.9 * JOBS          # nearly every job now ends in a sleep at the lock
assert 4.7 < batched[8]["rate"] / one < 5.3          # "about five times"
visits, batched_visits = JOBS, JOBS // BATCH
assert batched_visits * BATCH == JOBS

for n in COUNTS:
    print(f"threads {n} one_at_a_time {plain[n]['rate'] / one:.2f} batch {BATCH} {batched[n]['rate'] / one:.2f}")
print(f"lock_visits {visits} batched {batched_visits}")

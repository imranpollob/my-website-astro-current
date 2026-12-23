"""One block's burst on the toy machine, with and without a CPU limit."""
import _quota as q

LIMIT, THREADS = q.LIMIT, q.THREADS
free_ms, free = q.run(q.WORK_MS, THREADS, None)
lim_ms, lim = q.run(q.WORK_MS, THREADS, LIMIT)
quota_ms = LIMIT * q.PERIOD

assert free_ms == 200 and lim_ms == 725
assert lim_ms > 3 * free_ms                       # the limit stretches the burst
# each full period: run 25 ms on eight threads, then frozen 75 ms
assert lim[0] == (0, 25, 8) and lim[1] == (25, 100, 0)
assert q.throttled_periods(lim) == 7 and len(lim) == 15
assert all(e - s == 25 for s, e, n in lim if n) and all(e - s == 75 for s, e, n in lim if not n)
assert q.frozen_ms(lim) == 525
# while frozen, all eight cores of the toy machine run nothing
assert all(n == 0 for s, e, n in lim if e - s == 75)

free_done, lim_done = q.ARRIVE_MS + free_ms, q.ARRIVE_MS + lim_ms
assert free_done == 3700 and lim_done == 4225
assert q.DUE_MS == 4000 and q.GLOAS_DUE_MS == 3000
assert free_done < q.DUE_MS < lim_done            # on time without the limit, late with it

# average CPU use over one whole slot, as a share of the limit
share = q.WORK_MS / (q.SLOT_MS * LIMIT)
assert 0.066 < share < 0.067                      # "about seven percent of its limit"

print(f"limit_cpus {LIMIT} threads {THREADS} cores {q.CORES} period_ms {q.PERIOD} quota_ms {quota_ms}")
print(f"work_cpu_ms {q.WORK_MS} no_limit_ms {free_ms} limit_ms {lim_ms}")
print(f"run_ms {lim[0][1] - lim[0][0]} frozen_ms {lim[1][1] - lim[1][0]} throttled_periods {q.throttled_periods(lim)} total_frozen_ms {q.frozen_ms(lim)}")
print(f"arrive_ms {q.ARRIVE_MS} due_ms {q.DUE_MS} done_no_limit_ms {free_done} done_limit_ms {lim_done}")
print(f"average_share_of_limit_percent {100 * share:.1f}")
for s, e, n in lim:
    print(f"segment {s} {e} {n}")

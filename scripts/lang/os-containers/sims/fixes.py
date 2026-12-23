"""What changes the burst: more threads, fewer threads, a higher limit, no limit."""
import _quota as q

T = {(th, lim): q.run(q.WORK_MS, th, lim)[0] for th in (2, 8, 32) for lim in (2, 8, None)}
assert T[8, 2] == 725 and T[32, 2] == 725         # more threads buy nothing under the limit
assert T[2, 2] == 800                             # two threads never wait, but are slower
assert T[8, 8] == 200 and T[8, None] == 200       # a limit of eight CPUs never bites here
assert q.throttled_periods(q.run(q.WORK_MS, 2, 2)[1]) == 0
for (th, lim), ms in sorted(T.items(), key=lambda kv: (kv[0][0], kv[0][1] or 99)):
    print(f"threads {th} limit {lim or 'none'} ms {ms}")

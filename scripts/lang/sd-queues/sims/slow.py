"""A job takes longer than the hide time. Without and with a heartbeat that keeps it hidden."""
from _facts import SQS_HIDE_SECONDS as HIDE
from _queue import Queue
JOB_S, BEAT_S = 45, 10                      # toy: how long the job takes, and how often the worker calls in


def run(beat):
    q, started = Queue(HIDE), []
    q.put("report")
    q.take(0)
    started.append(0)
    for t in range(1, JOB_S):
        if beat and t % BEAT_S == 0:
            q.keep_hidden("report", t)
        if len(started) == 1 and q.take(t):
            started.append(t)
    q.done("report")
    return started


print(f"job takes {JOB_S} s, hidden for {HIDE} s")
print(f"no heartbeat: workers start at {run(False)}")
print(f"heartbeat every {BEAT_S} s: workers start at {run(True)}")
assert run(False) == [0, HIDE] and run(True) == [0]

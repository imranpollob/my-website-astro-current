"""A worker pays, then dies before saying done. Without and with a job id saved with the payment."""
from _facts import SQS_HIDE_SECONDS as HIDE
from _queue import Queue


def run(remember):
    q, bob, seen, log = Queue(HIDE), 0, set(), []
    q.put("pay-7")
    job = q.take(0)
    bob += 5
    seen.add(job)                           # the same database transaction as the payment
    log.append("t=0 worker one takes pay-7, pays, dies before done")
    assert q.take(HIDE - 1) is None         # still hidden
    job = q.take(HIDE)
    log.append(f"t={HIDE} {job} is visible again, worker two takes it")
    if remember and job in seen:
        log.append("worker two finds the id, moves nothing, says done")
    else:
        bob += 5
        log.append("worker two pays again, says done")
    q.done(job)
    assert not q.jobs
    return bob, log


for remember in (False, True):
    bob, log = run(remember)
    print("with job id:" if remember else "no job id:")
    for line in log:
        print("  " + line)
    print(f"  Bob has {bob}")
assert run(False)[0] == 10 and run(True)[0] == 5

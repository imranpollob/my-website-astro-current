"""Cut the power at a random step, 10,000 times, with and without a write-ahead log."""
import random

from _store import balanced, plain_steps, recover, rule_breaker_steps, run, wal_steps

TRIALS = 10_000


def deposits(rng):
    return [(rng.choice(["Alice", "Bob", "Carol"]), rng.randint(1, 9)) for _ in range(rng.randint(1, 6))]


rng = random.Random(7)
no_log_broken = log_broken = breaker_broken = 0
lost_acked = half = unacked_kept = mid_log = dirty_before = 0
for _ in range(TRIALS):
    deps = deposits(rng)

    steps = plain_steps(deps)
    disk, _log, _acked = run(steps, rng.randrange(len(steps) + 1))
    no_log_broken += not balanced(disk)

    steps = wal_steps(deps, rng)
    cut = rng.randrange(len(steps) + 1)
    disk, log, acked = run(steps, cut)
    dirty_before += not balanced(disk)  # before recovery the pages may disagree
    done = {r[1] for r in log if r[0] == "commit"}
    logged = {r[1] for r in log}
    mid_log += bool(logged - done)  # records on disk with no commit mark
    recover(disk, log)
    log_broken += not balanced(disk)
    lost_acked += bool(acked - set(disk["ledger"]))
    half += bool(set(disk["ledger"]) - done)
    unacked_kept += bool(done - acked)
    again = recover({"balance": dict(disk["balance"]), "ledger": dict(disk["ledger"])}, log)
    assert again == disk, "recovering twice changes nothing"

    steps = rule_breaker_steps(deps)
    disk, log, _acked = run(steps, rng.randrange(len(steps) + 1))
    breaker_broken += not balanced(recover(disk, log))

assert log_broken == 0 and lost_acked == 0 and half == 0
assert no_log_broken > 0 and breaker_broken > 0, "the checker can see a broken store"
assert mid_log > 0 and unacked_kept > 0 and dirty_before > 0

print("power cuts", TRIALS)
print("no log, books unbalanced", no_log_broken)
print("log first, books unbalanced after recovery", log_broken)
print("log first, acknowledged deposits lost", lost_acked)
print("log first, half applied deposits", half)
print("log first, cuts that left records with no commit mark", mid_log)
print("log first, cuts with a commit on disk but no reply sent", unacked_kept)
print("log first, pages disagreed before recovery", dirty_before)
print("page written before the log, books unbalanced", breaker_broken)

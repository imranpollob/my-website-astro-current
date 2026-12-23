"""Alice's five coins under each design, with one crash at the worst moment."""
from _queue import DESIGNS, Run, one_crash

cases = [("done first", "credit"), ("save first", "ack"), ("together", "commit"), ("together", "ack"),
         ("stamp then credit", "credit"), ("credit then stamp", "stamp")]
for design, before in cases:
    steps = DESIGNS[design]
    at = steps.index(before)
    run = Run([("alice", 5)])
    assert run.deliver(steps, lambda i: i == at) == "crash"
    saved_balance, saved_stamp, waiting = run.balance, len(run.stamps), len(run.queue)
    again = run.deliver(steps) if run.queue else "not sent again"
    assert not run.queue
    print(f"{design}: crash before {before}: balance {saved_balance} stamps {saved_stamp} queued {waiting}; "
          f"then {again}: balance {run.balance} deliveries {run.deliveries}")

# every single crash point of every design: what can go wrong
for design, steps in DESIGNS.items():
    ends = sorted({one_crash(design, at).balance for at in range(len(steps))})
    print(f"{design}: balances after any one crash: {ends}")

assert {d: sorted({one_crash(d, at).balance for at in range(len(s))}) for d, s in DESIGNS.items()} == {
    "done first": [0, 5],            # may lose, never doubles
    "save first": [5, 10],           # may double, never loses
    "together": [5],                 # exactly once at every crash point
    "stamp then credit": [0, 5],     # the stamp hides a lost credit
    "credit then stamp": [5, 10],    # the repeat finds no stamp
}

# a crash inside the database transaction leaves no trace of either write
run = Run([("alice", 5)])
run.deliver(DESIGNS["together"], lambda i: DESIGNS["together"][i] == "commit")
assert run.balance == 0 and not run.stamps and len(run.queue) == 1
# and two crashes in a row change nothing for the joint commit
for a in range(5):
    for b in range(5):
        run = Run([("alice", 5)])
        for at in (a, b):
            if run.queue:
                run.deliver(DESIGNS["together"], lambda i, at=at: i == at)
        while run.queue:
            run.deliver(DESIGNS["together"])
        assert run.balance == 5

"""Five servers: the log grows with two down and stops with three down."""
from _toy import LEADER, Run

for dead in (0, 1, 2, 3):
    run = Run(7, down_from_start=range(5, 5 - dead, -1), drop=0.0, ticks=600)
    for _ in range(run.ticks):
        run.step(chaos=False)
    leader = any(n.role == LEADER for i, n in run.nodes.items() if i not in run.down)
    done = len(run.committed)
    assert not any(run.broken.values())
    assert (leader and done > 0) if dead <= 2 else (not leader and done == 0)
    print(f"{dead} of 5 down: {'commits blocks' if done else 'commits nothing'}")

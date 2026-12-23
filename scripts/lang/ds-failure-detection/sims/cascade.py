"""A failure detector that declares busy nodes dead can take the whole set down.

Toy model: five RPC nodes, each able to answer 100 requests a second, share the load evenly.
A node at 100 percent or more answers heartbeats too late and is declared dead, one at a time;
its requests move to the others. One node stalls once, and is declared dead first.
"""
CAP = 100
NODES = 5


def run(total):
    alive = NODES - 1  # one node stalled and was declared dead
    steps = []
    while alive:
        each = total / alive
        steps.append((alive, each * 100 / CAP))
        if each < CAP:
            return steps, alive
        alive -= 1
    return steps, 0


for total in (400, 300):
    steps, left = run(total)
    print(f"load {total}: before, {total // NODES} percent each")
    for alive, pct in steps:
        print(f"  {alive} left, each at {pct:.0f} percent")
    print(f"  {left} still standing")
assert run(400)[1] == 0 and [round(p) for _, p in run(400)[0]] == [100, 133, 200, 400]
assert run(300) == ([(4, 75.0)], 4)
